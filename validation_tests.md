# Input Validation Test Cases

## ✅ Test 1: Valid Input (Should PASS)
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
**Expected:** Success (200)

---

## ❌ Test 2: Invalid Name (Should FAIL)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "John123",
  "pan": "ABCDE1234F",
  "phone": "9876543210",
  "email": "john@gmail.com",
  "device_id": "DEVICE_001",
  "ip_address": "192.168.1.1"
}'
```
**Expected:** Error "Name must be 2-100 characters, letters and spaces only"

---

## ❌ Test 3: Invalid PAN (Should FAIL)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "John Doe",
  "pan": "ABC",
  "phone": "9876543210",
  "email": "john@gmail.com",
  "device_id": "DEVICE_001",
  "ip_address": "192.168.1.1"
}'
```
**Expected:** Error "PAN must be exactly 10 alphanumeric characters"

---

## ❌ Test 4: Invalid Phone (Should FAIL)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "John Doe",
  "pan": "ABCDE1234F",
  "phone": "abc123",
  "email": "john@gmail.com",
  "device_id": "DEVICE_001",
  "ip_address": "192.168.1.1"
}'
```
**Expected:** Error "Phone must be 10-15 digits"

---

## ❌ Test 5: Invalid Email (Should FAIL)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "John Doe",
  "pan": "ABCDE1234F",
  "phone": "9876543210",
  "email": "not-an-email",
  "device_id": "DEVICE_001",
  "ip_address": "192.168.1.1"
}'
```
**Expected:** Error "Invalid email format"

---

## ❌ Test 6: Invalid IP Address (Should FAIL)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "John Doe",
  "pan": "ABCDE1234F",
  "phone": "9876543210",
  "email": "john@gmail.com",
  "device_id": "DEVICE_001",
  "ip_address": "999.999.999.999"
}'
```
**Expected:** Error "Invalid IP address format"

---

## ❌ Test 7: XSS Attack (Should FAIL)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "<script>alert(\"hack\")</script>",
  "pan": "ABCDE1234F",
  "phone": "9876543210",
  "email": "john@gmail.com",
  "device_id": "DEVICE_001",
  "ip_address": "192.168.1.1"
}'
```
**Expected:** Error "Name must be 2-100 characters, letters and spaces only"

---

## ❌ Test 8: Multiple Validation Errors (Should FAIL)
```bash
curl -X POST http://127.0.0.1:5000/register \
-H "Content-Type: application/json" \
-d '{
  "name": "J",
  "pan": "ABC",
  "phone": "123",
  "email": "bad-email",
  "device_id": "",
  "ip_address": "999.999.999.999"
}'
```
**Expected:** Multiple errors listed

---

## ✅ Test 9: Valid with Transaction Features (Should PASS)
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
  "transaction_features": [0.0, -1.35, -0.07, 2.53, 1.37, -0.33, 0.46, 0.23, 0.09, 0.36, 0.09, -0.55, -0.61, -0.99, -0.31, 1.46, -0.47, 0.20, 0.02, 0.40, 0.25, -0.01, 0.27, -0.11, 0.06, 0.12, -0.18, 0.13, -0.02, 149.62]
}'
```
**Expected:** Success (200)
