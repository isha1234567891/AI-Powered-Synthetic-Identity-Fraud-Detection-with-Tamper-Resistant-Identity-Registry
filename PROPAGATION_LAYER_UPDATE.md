# Propagation Layer Update - Recipient Field Added

## What Changed

Added **recipient_id** field to enable real-time network-based fraud detection for new transactions.

---

## Changes Made

### 1. Frontend (`RegistrationForm.jsx`)
- ✅ Added `recipient_id` field to form
- ✅ Added to initial state
- ✅ Added validation
- ✅ Included in payload sent to backend

### 2. Validation (`validation.js`)
- ✅ Added `validateRecipientId()` function
- ✅ Optional field (can be empty)
- ✅ If provided: must be alphanumeric, 3-20 characters

### 3. Backend Route (`auth_routes.py`)
- ✅ Extract `recipient_id` from request
- ✅ Pass to `build_transaction_data()`
- ✅ Pass to `get_propagation_score(user_id, recipient_id)`

### 4. ML Model (`fraud_model.py`)
- ✅ Updated `get_propagation_score()` signature to accept `recipient_id`
- ✅ Check sender's historical risk (from profiles)
- ✅ Check recipient's risk (from profiles)
- ✅ Combine: `max(sender_risk, recipient_risk × 0.8)`

---

## How It Works Now

### Scenario 1: New sender → Known fraudster recipient
```
user_id = "C9999999999" (not in profiles)
recipient_id = "C1305486145" (known fraudster, score 0.9)

Result: propagation_score = 0.9 × 0.8 = 0.72 (HIGH RISK!)
```

### Scenario 2: Known sender → New recipient
```
user_id = "C1231006815" (in profiles, score 0.6)
recipient_id = "C8888888888" (not in profiles)

Result: propagation_score = 0.6 (sender's historical risk)
```

### Scenario 3: Both new
```
user_id = "C9999999999" (not in profiles)
recipient_id = "C8888888888" (not in profiles)

Result: propagation_score = 0.0 (no known risk)
```

### Scenario 4: Both known
```
user_id = "C1231006815" (score 0.6)
recipient_id = "C1305486145" (score 0.9)

Result: propagation_score = max(0.6, 0.9×0.8) = 0.72
```

### Scenario 5: Recipient field left empty
```
user_id = "C1231006815" (score 0.6)
recipient_id = "" (empty)

Result: propagation_score = 0.6 (only sender risk)
```

---

## Why This Matters

**Before**: Propagation layer only worked for users already in PaySim dataset (4.27M users). New users always got 0.0.

**After**: Even if sender is new, if they're sending money to a known fraudster, the system detects it immediately.

---

## Testing

1. **Test with known fraudster recipient**:
   - user_id: `C9999999999` (new)
   - recipient_id: `C1305486145` (known fraudster in PaySim)
   - Expected: High propagation score

2. **Test with empty recipient**:
   - user_id: `C1231006815` (known)
   - recipient_id: `` (empty)
   - Expected: Works as before (sender-only check)

3. **Test with both new**:
   - user_id: `C9999999999` (new)
   - recipient_id: `C8888888888` (new)
   - Expected: propagation_score = 0.0

---

## Formula

```python
sender_risk = profiles.get(user_id, 0.0)
recipient_risk = profiles.get(recipient_id, 0.0) if recipient_id else 0.0
propagation_score = max(sender_risk, recipient_risk × 0.8)
```

**Why 0.8 weight?** Sending money to a known fraudster is a strong signal, but slightly less than being a fraudster yourself.

---

## No Retraining Needed

- ✅ Profiles already built (4.27M users)
- ✅ Just using existing data in a smarter way
- ✅ No model retraining required
- ✅ Backend restart not needed (code changes only)
