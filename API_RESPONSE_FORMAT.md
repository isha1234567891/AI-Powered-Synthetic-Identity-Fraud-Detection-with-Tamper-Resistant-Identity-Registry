# Updated API Response Format - Frontend-Friendly

## Overview
The `/register` endpoint now returns a structured, frontend-friendly JSON response with identity validation scores and explanations.

---

## Complete API Response Structure

```json
{
  "message": "Identity registered successfully",
  "identity_hash": "a3f5e8d9c2b1f4a7e6d8c9b2a1f3e5d7",
  "risk_level": "High",
  "fraud_score": 68.5,
  
  "score_breakdown": {
    "ml_fraud_probability": 54.0,
    "identity_behavior_score": 50.0,
    "network_propagation_score": 50.0,
    "identity_validation_score": 100.0
  },
  
  "explanations": {
    "transaction_fraud": [
      "High-risk transaction type: TRANSFER",
      "Transaction amount is large relative to available balance",
      "Unusually high transaction amount"
    ],
    "identity_validation": [
      "PAN does not match surname - possible identity fabrication",
      "Email does not contain name - suspicious pattern",
      "Disposable email detected - high fraud indicator",
      "Multiple identity mismatches detected - likely synthetic identity"
    ]
  },
  
  "identity_verification": {
    "pan_name_match": "Fail",
    "email_name_match": "Fail",
    "disposable_email": "Detected",
    "overall_status": "Suspicious"
  },
  
  "blockchain": {
    "block_index": 42,
    "timestamp": "2024-03-30T14:30:00"
  }
}
```

---

## Response Fields Explained

### Top Level
| Field | Type | Description |
|-------|------|-------------|
| `message` | string | Success/error message |
| `identity_hash` | string | SHA-256 hash of identity |
| `risk_level` | string | Low / Medium / High / Critical |
| `fraud_score` | number | Overall fraud score (0-100) |

### Score Breakdown
| Field | Type | Description |
|-------|------|-------------|
| `ml_fraud_probability` | number | Transaction fraud score (0-100) |
| `identity_behavior_score` | number | User behavior score (0-100) |
| `network_propagation_score` | number | Network risk score (0-100) |
| `identity_validation_score` | number | Synthetic identity score (0-100) |

### Explanations
| Field | Type | Description |
|-------|------|-------------|
| `transaction_fraud` | array | List of transaction fraud reasons |
| `identity_validation` | array | List of identity verification issues |

### Identity Verification
| Field | Type | Description |
|-------|------|-------------|
| `pan_name_match` | string | "Pass" or "Fail" |
| `email_name_match` | string | "Pass" or "Fail" |
| `disposable_email` | string | "Detected" or "Not Detected" |
| `overall_status` | string | "Verified" or "Suspicious" |

### Blockchain
| Field | Type | Description |
|-------|------|-------------|
| `block_index` | number | Block number in blockchain |
| `timestamp` | string | ISO 8601 timestamp |

---

## Example Responses

### Example 1: Low Risk (Legitimate Identity)

**Request:**
```json
{
  "name": "Rajesh Kumar",
  "email": "rajesh.kumar@gmail.com",
  "phone": "9876543210",
  "pan": "ABCDK1234F",
  "device_id": "device-123",
  "ip_address": "192.168.1.100",
  "user_id": "C1234567890",
  "transaction_type": "PAYMENT",
  "amount": 5000.00,
  "oldbalanceOrg": 100000.00,
  "newbalanceOrig": 95000.00,
  "recipient_id": "M9876543210"
}
```

**Response:**
```json
{
  "message": "Identity registered successfully",
  "identity_hash": "7f3a2b1c9d8e5f4a6b7c8d9e0f1a2b3c",
  "risk_level": "Low",
  "fraud_score": 12.5,
  
  "score_breakdown": {
    "ml_fraud_probability": 0.0,
    "identity_behavior_score": 50.0,
    "network_propagation_score": 0.0,
    "identity_validation_score": 0.0
  },
  
  "explanations": {
    "transaction_fraud": [],
    "identity_validation": [
      "All identity verification checks passed"
    ]
  },
  
  "identity_verification": {
    "pan_name_match": "Pass",
    "email_name_match": "Pass",
    "disposable_email": "Not Detected",
    "overall_status": "Verified"
  },
  
  "blockchain": {
    "block_index": 1,
    "timestamp": "2024-03-30T14:30:00"
  }
}
```

---

### Example 2: High Risk (Synthetic Identity)

**Request:**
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

**Response:**
```json
{
  "message": "Identity registered successfully",
  "identity_hash": "9e8d7c6b5a4f3e2d1c0b9a8f7e6d5c4b",
  "risk_level": "High",
  "fraud_score": 68.5,
  
  "score_breakdown": {
    "ml_fraud_probability": 54.0,
    "identity_behavior_score": 50.0,
    "network_propagation_score": 50.0,
    "identity_validation_score": 100.0
  },
  
  "explanations": {
    "transaction_fraud": [
      "High-risk transaction type: TRANSFER",
      "Transaction amount is large relative to available balance",
      "Unusually high transaction amount"
    ],
    "identity_validation": [
      "PAN does not match surname - possible identity fabrication",
      "Email does not contain name - suspicious pattern",
      "Disposable email detected - high fraud indicator",
      "Multiple identity mismatches detected - likely synthetic identity"
    ]
  },
  
  "identity_verification": {
    "pan_name_match": "Fail",
    "email_name_match": "Fail",
    "disposable_email": "Detected",
    "overall_status": "Suspicious"
  },
  
  "blockchain": {
    "block_index": 2,
    "timestamp": "2024-03-30T14:35:00"
  }
}
```

---

### Example 3: Medium Risk (Partial Mismatch)

**Request:**
```json
{
  "name": "Priya Sharma",
  "email": "priya@yopmail.com",
  "phone": "9123456789",
  "pan": "LMNOS7890S",
  "device_id": "device-456",
  "ip_address": "192.168.1.150",
  "user_id": "C5555666677",
  "transaction_type": "CASH_OUT",
  "amount": 180000.00,
  "oldbalanceOrg": 250000.00,
  "newbalanceOrig": 70000.00,
  "recipient_id": "M1234567890"
}
```

**Response:**
```json
{
  "message": "Identity registered successfully",
  "identity_hash": "5c4b3a2f1e0d9c8b7a6f5e4d3c2b1a0f",
  "risk_level": "Medium",
  "fraud_score": 45.0,
  
  "score_breakdown": {
    "ml_fraud_probability": 25.0,
    "identity_behavior_score": 50.0,
    "network_propagation_score": 0.0,
    "identity_validation_score": 100.0
  },
  
  "explanations": {
    "transaction_fraud": [
      "High-risk transaction type: CASH_OUT"
    ],
    "identity_validation": [
      "Email does not contain name - suspicious pattern",
      "Disposable email detected - high fraud indicator",
      "Multiple identity mismatches detected - likely synthetic identity"
    ]
  },
  
  "identity_verification": {
    "pan_name_match": "Pass",
    "email_name_match": "Fail",
    "disposable_email": "Detected",
    "overall_status": "Suspicious"
  },
  
  "blockchain": {
    "block_index": 3,
    "timestamp": "2024-03-30T14:40:00"
  }
}
```

---

## Frontend Integration Guide

### Display Risk Level with Color Coding

```javascript
const getRiskColor = (riskLevel) => {
  const colors = {
    'Low': '#10B981',      // Green
    'Medium': '#F59E0B',   // Orange
    'High': '#EF4444',     // Red
    'Critical': '#7F1D1D'  // Dark Red
  };
  return colors[riskLevel] || '#6B7280';
};
```

### Display Score Breakdown

```javascript
const ScoreBreakdown = ({ scoreBreakdown }) => (
  <div>
    <h3>Score Breakdown</h3>
    <div>Transaction Fraud: {scoreBreakdown.ml_fraud_probability}%</div>
    <div>User Behavior: {scoreBreakdown.identity_behavior_score}%</div>
    <div>Network Risk: {scoreBreakdown.network_propagation_score}%</div>
    <div>Identity Validation: {scoreBreakdown.identity_validation_score}%</div>
  </div>
);
```

### Display Explanations

```javascript
const Explanations = ({ explanations }) => (
  <div>
    <h3>Transaction Fraud Indicators</h3>
    <ul>
      {explanations.transaction_fraud.map((item, i) => (
        <li key={i}>{item}</li>
      ))}
    </ul>
    
    <h3>Identity Verification Issues</h3>
    <ul>
      {explanations.identity_validation.map((item, i) => (
        <li key={i}>{item}</li>
      ))}
    </ul>
  </div>
);
```

### Display Identity Verification Status

```javascript
const IdentityVerification = ({ verification }) => (
  <div>
    <h3>Identity Verification</h3>
    <div>
      <span>PAN-Name Match: </span>
      <span style={{ color: verification.pan_name_match === 'Pass' ? 'green' : 'red' }}>
        {verification.pan_name_match}
      </span>
    </div>
    <div>
      <span>Email-Name Match: </span>
      <span style={{ color: verification.email_name_match === 'Pass' ? 'green' : 'red' }}>
        {verification.email_name_match}
      </span>
    </div>
    <div>
      <span>Disposable Email: </span>
      <span style={{ color: verification.disposable_email === 'Not Detected' ? 'green' : 'red' }}>
        {verification.disposable_email}
      </span>
    </div>
    <div>
      <span>Overall Status: </span>
      <strong style={{ color: verification.overall_status === 'Verified' ? 'green' : 'red' }}>
        {verification.overall_status}
      </strong>
    </div>
  </div>
);
```

---

## Benefits of New Response Format

✅ **Structured**: Clear hierarchy and grouping
✅ **Frontend-Friendly**: Easy to parse and display
✅ **Human-Readable**: Pass/Fail instead of 0/1
✅ **Explanations**: Clear reasons for each score
✅ **Actionable**: Shows exactly what failed
✅ **Consistent**: Same format for all responses

---

## Error Response Format

```json
{
  "message": "Validation failed",
  "errors": [
    "Name must be 2-100 characters, letters and spaces only",
    "Invalid email format"
  ]
}
```

---

**API response is now production-ready and frontend-friendly!** 🚀
