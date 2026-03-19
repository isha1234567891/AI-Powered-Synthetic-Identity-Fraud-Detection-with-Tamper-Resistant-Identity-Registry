# API Test Examples

## 1. Register with AUTO-GENERATED features (Demo Mode)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "John Doe",
  "pan": "ABCDE1234F",
  "phone": "9876543210",
  "email": "john@gmail.com",
  "device_id": "DEVICE_001",
  "ip_address": "192.168.1.1"
}'
```

## 2. Register with REAL transaction features (Production Mode)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "Jane Smith",
  "pan": "XYZAB5678C",
  "phone": "9123456789",
  "email": "jane@yahoo.com",
  "device_id": "DEVICE_002",
  "ip_address": "192.168.1.2",
  "transaction_features": [
    50000.0,
    -1.359807134,
    -0.072781173,
    2.536346738,
    1.378155224,
    -0.338320770,
    0.462387778,
    0.239598554,
    0.098697901,
    0.363786970,
    0.090794172,
    -0.551599533,
    -0.617800856,
    -0.991389847,
    -0.311169354,
    1.468176972,
    -0.470400525,
    0.207971242,
    0.025790650,
    0.403992960,
    0.251412098,
    -0.018306778,
    0.277837576,
    -0.110473910,
    0.066928075,
    0.128539358,
    -0.189114844,
    0.133558377,
    -0.021053053,
    149.62
  ]
}'
```

## 3. Test with INVALID features (should fail)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "Bad User",
  "pan": "BAD123",
  "phone": "1234567890",
  "email": "bad@test.com",
  "device_id": "DEVICE_003",
  "ip_address": "192.168.1.3",
  "transaction_features": [1, 2, 3]
}'
```
**Expected:** Error message "transaction_features must be a list of 30 numeric values"

## 4. High-Risk Transaction Example
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "Suspicious User",
  "pan": "SUS999",
  "phone": "99",
  "email": "scam@tempmail.com",
  "device_id": "DEVICE_004",
  "ip_address": "10.10.10.10",
  "transaction_features": [
    86400.0,
    5.5,
    -3.2,
    4.8,
    2.1,
    -1.5,
    3.3,
    -2.7,
    1.9,
    -4.1,
    2.8,
    3.6,
    -2.3,
    4.2,
    -1.8,
    2.5,
    -3.9,
    1.7,
    -2.1,
    3.4,
    -1.2,
    2.9,
    -3.5,
    1.4,
    -2.6,
    3.1,
    -1.9,
    2.3,
    -3.7,
    15000.0
  ]
}'
```

## Notes:
- **Without `transaction_features`**: System generates realistic synthetic features
- **With `transaction_features`**: System uses provided features (must be exactly 30 values)
- **Feature order**: [Time, V1, V2, ..., V28, Amount]
