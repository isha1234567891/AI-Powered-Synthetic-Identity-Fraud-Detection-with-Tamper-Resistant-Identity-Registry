# Error Handling Test Cases

## Test 1: Valid Request (Should work and log)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "Test User",
  "pan": "TEST123456",
  "phone": "9876543210",
  "email": "test@gmail.com",
  "device_id": "DEVICE_001",
  "ip_address": "192.168.1.1"
}'
```
**Expected:** Success + logs created in `backend/logs/`

---

## Test 2: Invalid JSON (Should handle gracefully)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d 'invalid json'
```
**Expected:** Error 400 with message

---

## Test 3: Missing Fields (Should validate and log)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "Test User"
}'
```
**Expected:** Error 400 "Missing required fields"

---

## Test 4: Fraud Detection (Should log fraud attempt)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "Fraud User",
  "pan": "FRAUD99999",
  "phone": "99",
  "email": "scam@tempmail.com",
  "device_id": "FRAUD_DEV",
  "ip_address": "99.99.99.99"
}'
```
**Expected:** Success but logs "FRAUD DETECTION" warning

---

## Check Logs
```bash
# View today's log file
cat backend/logs/fraud_detection_$(date +%Y%m%d).log

# Or tail in real-time
tail -f backend/logs/fraud_detection_$(date +%Y%m%d).log
```

**You should see:**
- INFO: REGISTRATION entries
- WARNING: FRAUD DETECTION entries
- INFO: VALIDATION FAILED entries
- ERROR: Any errors that occurred
