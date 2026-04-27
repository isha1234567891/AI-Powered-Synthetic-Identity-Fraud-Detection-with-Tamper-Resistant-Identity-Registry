# Identity Model Integration Guide

## Quick Start

### Import and Use
```python
from backend.models.identity_model import get_identity_fraud_probability

# Simple usage - just get probability
probability = get_identity_fraud_probability(
    pan_name_match=0,
    email_name_match=0,
    is_disposable_email=1,
    combined_mismatch_score=0.85
)

print(f"Fake identity probability: {probability:.2%}")
# Output: Fake identity probability: 100.00%
```

### With Explanation
```python
from backend.models.identity_model import get_identity_fraud_details

# Get probability + explanation
probability, explanation = get_identity_fraud_details(
    pan_name_match=0,
    email_name_match=1,
    is_disposable_email=1,
    combined_mismatch_score=0.65
)

print(f"Probability: {probability}")
print(f"Reasons: {explanation}")
```

## Integration with auth_routes.py

### Step 1: Import the module
```python
from models.identity_model import get_identity_fraud_details
```

### Step 2: Add to /register endpoint
```python
@auth_bp.route("/register", methods=["POST"])
def register():
    # ... existing validation code ...
    
    # Calculate identity verification features
    pan_name_match = 1 if check_pan_name_match(name, pan) else 0
    email_name_match = 1 if check_email_name_match(name, email) else 0
    is_disposable_email = 1 if check_disposable_email(email) else 0
    combined_mismatch_score = calculate_mismatch_score(name, pan, email, phone)
    
    # Get synthetic identity score
    identity_fraud_prob, identity_explanation = get_identity_fraud_details(
        pan_name_match=pan_name_match,
        email_name_match=email_name_match,
        is_disposable_email=is_disposable_email,
        combined_mismatch_score=combined_mismatch_score
    )
    
    # Update final score calculation
    final_score, risk_level = compute_final_score(
        ml_score,
        identity_score,
        propagation_score,
        identity_fraud_prob  # Add 4th layer
    )
    
    # Add to response
    return jsonify({
        "message": "Identity registered successfully",
        "identity_hash": identity_hash,
        "risk_level": risk_level,
        "fraud_score": round(final_score * 100, 2),
        "ml_fraud_probability": round(ml_score * 100, 2),
        "identity_score": round(identity_score * 100, 2),
        "propagation_score": round(propagation_score * 100, 2),
        "identity_fraud_probability": round(identity_fraud_prob * 100, 2),  # NEW
        "ml_explanation": ml_explanation,
        "identity_explanation": identity_explanation,  # NEW
        "block_index": len(registry.chain),
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%S')
    })
```

## Helper Functions to Implement

### 1. PAN-Name Match
```python
def check_pan_name_match(name: str, pan: str) -> bool:
    """
    Check if PAN matches name.
    PAN format: ABCDE1234F (5th char is first letter of last name)
    """
    if not pan or len(pan) != 10:
        return False
    
    # Extract last name initial from PAN (5th character)
    pan_initial = pan[4].upper()
    
    # Extract last name from full name
    name_parts = name.strip().split()
    if len(name_parts) < 2:
        return False
    
    last_name_initial = name_parts[-1][0].upper()
    
    return pan_initial == last_name_initial
```

### 2. Email-Name Match
```python
def check_email_name_match(name: str, email: str) -> bool:
    """
    Check if email contains name.
    """
    if not email or '@' not in email:
        return False
    
    email_local = email.split('@')[0].lower()
    name_lower = name.lower().replace(' ', '')
    
    # Check if name appears in email
    return name_lower in email_local or any(
        part.lower() in email_local 
        for part in name.split() 
        if len(part) > 2
    )
```

### 3. Disposable Email Check
```python
DISPOSABLE_DOMAINS = {
    'tempmail.com', 'guerrillamail.com', '10minutemail.com',
    'throwaway.email', 'mailinator.com', 'trashmail.com',
    'yopmail.com', 'fakeinbox.com', 'maildrop.cc'
}

def check_disposable_email(email: str) -> bool:
    """
    Check if email is from disposable email provider.
    """
    if not email or '@' not in email:
        return False
    
    domain = email.split('@')[1].lower()
    return domain in DISPOSABLE_DOMAINS
```

### 4. Combined Mismatch Score
```python
def calculate_mismatch_score(name: str, pan: str, email: str, phone: str) -> float:
    """
    Calculate overall mismatch score (0-1).
    Higher score = more suspicious.
    """
    score = 0.0
    
    # PAN mismatch (40% weight)
    if not check_pan_name_match(name, pan):
        score += 0.4
    
    # Email mismatch (30% weight)
    if not check_email_name_match(name, email):
        score += 0.3
    
    # Disposable email (20% weight)
    if check_disposable_email(email):
        score += 0.2
    
    # Phone format issues (10% weight)
    if not phone or len(phone) < 10:
        score += 0.1
    
    return round(score, 4)
```

## Update risk_engine.py

```python
def compute_final_score(ml_score, identity_score, propagation_score, identity_fraud_score):
    """
    4-layer weighted ensemble for fraud detection.
    
    Args:
        ml_score: Transaction fraud probability (0-1)
        identity_score: User behavior score (0-1)
        propagation_score: Network risk score (0-1)
        identity_fraud_score: Synthetic identity probability (0-1)
    
    Returns:
        (final_score, risk_level)
    """
    final_score = (
        0.35 * ml_score +              # Transaction patterns
        0.25 * identity_score +        # User behavior
        0.15 * propagation_score +     # Network risk
        0.25 * identity_fraud_score    # Identity verification (NEW!)
    )
    
    final_score = round(max(0.0, min(1.0, final_score)), 4)
    return final_score, assign_risk_level(final_score)
```

## API Response Example

```json
{
  "message": "Identity registered successfully",
  "identity_hash": "a3f5e8d9c2b1f4a7e6d8c9b2a1f3e5d7",
  "risk_level": "High",
  "fraud_score": 68.5,
  "ml_fraud_probability": 54.0,
  "identity_score": 50.0,
  "propagation_score": 50.0,
  "identity_fraud_probability": 100.0,
  "ml_explanation": [
    "High-risk transaction type: TRANSFER",
    "Transaction amount is large relative to available balance"
  ],
  "identity_explanation": [
    "PAN does not match name - high fraud indicator",
    "Email does not match name - suspicious pattern",
    "Disposable email detected - common in synthetic identities",
    "Very high mismatch score (0.85) - multiple inconsistencies"
  ],
  "block_index": 42,
  "timestamp": "2024-03-30T14:30:00"
}
```

## Testing

```bash
# Test the module
python backend/models/identity_model.py
```

## Notes

- Model is cached after first load (lazy loading)
- All inputs are validated and converted to correct types
- Returns probability as float (0-1)
- Explanation is human-readable list of strings
- Production-ready with error handling
