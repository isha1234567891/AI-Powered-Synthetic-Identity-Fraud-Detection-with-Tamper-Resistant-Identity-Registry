# Backend Testing Guide

## Prerequisites

1. **Start Backend Server**
```bash
cd backend
python app.py
```

Expected output:
```
* Running on http://0.0.0.0:5000
* Debug mode: on
```

2. **Install requests library** (for Python testing)
```bash
pip install requests
```

---

## Method 1: Automated Testing (Recommended)

### Run the test script:
```bash
python test_backend_api.py
```

This will test:
- ✅ Legitimate identity (Low risk)
- ✅ Synthetic identity (High risk)
- ✅ Partial mismatch (Medium risk)
- ✅ Validation errors
- ✅ Duplicate detection
- ✅ Blockchain validation
- ✅ Get all identities

---

## Method 2: Manual Testing with cURL

### Test 1: Legitimate Identity (Low Risk)

```bash
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Rajesh Kumar\",
    \"email\": \"rajesh.kumar@gmail.com\",
    \"phone\": \"9876543210\",
    \"pan\": \"ABCDK1234F\",
    \"device_id\": \"device-001\",
    \"ip_address\": \"192.168.1.100\",
    \"user_id\": \"C1234567890\",
    \"transaction_type\": \"PAYMENT\",
    \"amount\": 5000.00,
    \"oldbalanceOrg\": 100000.00,
    \"newbalanceOrig\": 95000.00,
    \"recipient_id\": \"M9876543210\"
  }"
```

**Expected Response:**
```json
{
  "risk_level": "Low",
  "fraud_score": 10-20,
  "identity_validation_score": 0,
  "identity_verification": {
    "overall_status": "Verified"
  }
}
```

---

### Test 2: Synthetic Identity (High Risk)

```bash
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Fake User\",
    \"email\": \"random@tempmail.com\",
    \"phone\": \"9999999999\",
    \"pan\": \"XYZPQ5678M\",
    \"device_id\": \"device-999\",
    \"ip_address\": \"192.168.1.250\",
    \"user_id\": \"C1000036340\",
    \"transaction_type\": \"TRANSFER\",
    \"amount\": 550000.00,
    \"oldbalanceOrg\": 600000.00,
    \"newbalanceOrig\": 50000.00,
    \"recipient_id\": \"C1000086512\"
  }"
```

**Expected Response:**
```json
{
  "risk_level": "High" or "Critical",
  "fraud_score": 60-80,
  "identity_validation_score": 100,
  "explanations": {
    "identity_validation": [
      "PAN does not match surname - possible identity fabrication",
      "Email does not contain name - suspicious pattern",
      "Disposable email detected - high fraud indicator"
    ]
  },
  "identity_verification": {
    "overall_status": "Suspicious"
  }
}
```

---

### Test 3: Validate Blockchain

```bash
curl http://localhost:5000/validate-chain
```

**Expected Response:**
```json
{
  "valid": true,
  "message": "Blockchain integrity verified",
  "chain_length": 2
}
```

---

### Test 4: Get All Identities

```bash
curl http://localhost:5000/identities
```

**Expected Response:**
```json
{
  "identities": [...],
  "risk_distribution": {
    "Low": 1,
    "Medium": 0,
    "High": 1,
    "Critical": 0
  },
  "total_count": 2
}
```

---

## Method 3: Testing with Postman

### Setup:
1. Open Postman
2. Create new request
3. Set method to `POST`
4. URL: `http://localhost:5000/register`
5. Headers: `Content-Type: application/json`
6. Body: Select `raw` and `JSON`

### Test Data:

**Legitimate Identity:**
```json
{
  "name": "Rajesh Kumar",
  "email": "rajesh.kumar@gmail.com",
  "phone": "9876543210",
  "pan": "ABCDK1234F",
  "device_id": "device-001",
  "ip_address": "192.168.1.100",
  "user_id": "C1234567890",
  "transaction_type": "PAYMENT",
  "amount": 5000.00,
  "oldbalanceOrg": 100000.00,
  "newbalanceOrig": 95000.00,
  "recipient_id": "M9876543210"
}
```

**Synthetic Identity:**
```json
{
  "name": "Fake User",
  "email": "random@tempmail.com",
  "phone": "9999999999",
  "pan": "XYZPQ5678M",
  "device_id": "device-999",
  "ip_address": "192.168.1.250",
  "user_id": "C1000036340",
  "transaction_type": "TRANSFER",
  "amount": 550000.00,
  "oldbalanceOrg": 600000.00,
  "newbalanceOrig": 50000.00,
  "recipient_id": "C1000086512"
}
```

---

## What to Check in Response

### ✅ Score Breakdown
```json
"score_breakdown": {
  "ml_fraud_probability": 54.0,
  "identity_behavior_score": 50.0,
  "network_propagation_score": 50.0,
  "identity_validation_score": 100.0  ← NEW 4th layer
}
```

### ✅ Identity Validation Explanation
```json
"explanations": {
  "identity_validation": [
    "PAN does not match surname - possible identity fabrication",
    "Email does not contain name - suspicious pattern",
    "Disposable email detected - high fraud indicator"
  ]
}
```

### ✅ Identity Verification Status
```json
"identity_verification": {
  "pan_name_match": "Fail",
  "email_name_match": "Fail",
  "disposable_email": "Detected",
  "overall_status": "Suspicious"
}
```

---

## Common Issues & Solutions

### Issue 1: Connection Refused
**Error:** `Connection refused` or `Cannot connect`

**Solution:**
```bash
# Make sure backend is running
cd backend
python app.py
```

### Issue 2: Module Not Found
**Error:** `ModuleNotFoundError: No module named 'models.identity_model'`

**Solution:**
```bash
# Make sure you're in the project root
cd "c:\Users\Isha Thakur\OneDrive\Documents\Projects\AI syntentic fraud detection images\project"

# Run from backend directory
cd backend
python app.py
```

### Issue 3: Model Not Found
**Error:** `FileNotFoundError: Identity model not found`

**Solution:**
```bash
# Train the identity model first
python training/train_identity_model.py
```

### Issue 4: Import Error
**Error:** `ImportError: cannot import name 'compute_all_identity_features'`

**Solution:**
Make sure all files are created:
- `backend/models/identity_model.py`
- `backend/services/identity_features.py`
- `backend/models/identity_model.pkl`

---

## Expected Test Results

| Test Case | Risk Level | Identity Validation Score | Status |
|-----------|------------|---------------------------|--------|
| Legitimate Identity | Low | 0% | Verified |
| Synthetic Identity | High/Critical | 100% | Suspicious |
| Partial Mismatch | Medium | 50-100% | Suspicious |
| Validation Errors | N/A | N/A | 400 Error |
| Duplicate Identity | N/A | N/A | 400 Error |

---

## Quick Test Commands

```bash
# 1. Start backend
cd backend && python app.py

# 2. In another terminal, run tests
python test_backend_api.py

# 3. Check logs
tail -f backend/logs/fraud_detection_*.log
```

---

## Success Indicators

✅ Backend starts without errors
✅ All 4 scores are calculated (ml, identity, propagation, validation)
✅ Identity validation explanations are generated
✅ Risk levels are assigned correctly
✅ Blockchain validation passes
✅ Duplicate detection works

---

**Your backend is ready for testing!** 🚀
