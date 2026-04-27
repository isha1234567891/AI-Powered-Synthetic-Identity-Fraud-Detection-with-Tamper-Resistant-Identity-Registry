# AI Synthetic Fraud Detection - Detailed Project Documentation

## 1) Project Objective

This system detects fraud in two stages:

1. **Identity verification at registration time** (synthetic identity detection).
2. **Transaction fraud scoring after registration** (4-layer risk engine).

It combines:
- Input validation and sanitization
- ML-based scoring (Random Forest)
- Behavioral and propagation heuristics
- SQLite-backed audit trail with blockchain-like hash chaining


## 2) High-Level Architecture

### Frontend (React + Vite)
- Main routes in `frontend/src/App.jsx`:
  - `/` -> Dashboard
  - `/registration` -> New user registration
  - `/transaction` -> Transaction submission and fraud result
  - `/register` -> Legacy/older test page
  - `/blockchain` -> Chain validation and identity list
- API client in `frontend/src/services/api.js` using Axios.

### Backend (Flask)
- Entry point: `backend/app.py`
- Route blueprints:
  - `auth_routes.py` -> registration + chain endpoints
  - `transaction_routes.py` -> transaction scoring endpoints
  - `user_routes.py` -> user data and status update endpoints
- Core service modules:
  - `services/identity_features.py`
  - `services/risk_engine.py`
  - `security/validation.py`

### Data + Ledger
- SQLite DB manager: `backend/database/db_manager.py`
- Blockchain-like identity registry: `backend/blockchain/registry.py`
- Hash-link block object: `backend/blockchain/block.py`


## 3) Existing API Surface

### Identity / Registration APIs
- `POST /register`
- `GET /validate-chain`
- `GET /identities`

### Transaction APIs
- `POST /transaction`
- `GET /transaction/<transaction_id>`
- `GET /user/<user_id>/transactions`
- `GET /transactions`

### User APIs
- `GET /user/<user_id>`
- `GET /users`
- `PUT /user/<user_id>/status`


## 4) Database Schema and Stored Fields

## `users` table
- `user_id` (unique business ID like `USER_12345678`)
- Identity fields: `name`, `email`, `phone`, `pan`, `device_id`, `ip_address`
- `identity_hash` (deterministic identity hash)
- `identity_validation_score` (0-1)
- `identity_status` (`Verified` or `Rejected` in current flow)
- `can_transact` (boolean gate for transaction permission)
- `is_active`, timestamps

## `transactions` table
- `transaction_id` (unique like `TXN_1234567890`)
- `user_id` (FK to `users.user_id`)
- Transaction fields: `transaction_type`, `amount`, `oldbalanceOrg`, `newbalanceOrig`, `recipient_id`
- Output fields: `fraud_score`, `risk_level`, `status`
- Layer scores:
  - `ml_fraud_probability`
  - `identity_behavior_score`
  - `network_propagation_score`
  - `identity_validation_score`
- `explanations` (JSON text)

## `identity_registry` table
- Block metadata: `index_num`, `timestamp`, `previous_hash`, `current_hash`
- Identity/audit fields: `identity_hash`, `pan`, `phone`, `email`, `device_id`, `ip_address`
- Scoring fields: `risk_level`, `final_score`


## 5) Flow 1 - Registration and Identity Verification

### Step-by-step execution (`POST /register`)

1. **Receive identity payload**
   - Required: `name`, `pan`, `phone`, `email`, `device_id`, `ip_address`.

2. **Validation layer (`security/validation.py`)**
   - `validate_name(name)` -> letters/spaces only, length 2-100
   - `validate_pan(pan)` -> alphanumeric, length 10
   - `validate_phone(phone)` -> digits only after separator cleanup, length 10-15
   - `validate_email(email)` -> basic email regex, max 100 chars
   - `validate_device_id(device_id)` -> `[a-zA-Z0-9_-]+`, max 50 chars
   - `validate_ip_address(ip)` -> IPv4 regex + each octet in `[0,255]`
   - If invalid -> HTTP 400 with error list.

3. **Sanitization**
   - `sanitize_string(...)` removes unsafe content and limits length.
   - PAN uppercased.

4. **Duplicate checks**
   - Existing user by email/phone/PAN rejected (HTTP 400).

5. **Identity feature extraction (`services/identity_features.py`)**
   - `pan_name_match`:
     - Checks PAN 5th character vs surname initial.
   - `email_name_match`:
     - Checks if first name appears in email local part.
   - `is_disposable_email`:
     - Checks email domain in disposable-domain list.
   - `combined_mismatch_score`:
     - Binary `1` if any mismatch/disposable condition, else `0`.

6. **Identity model inference**
   - `get_identity_fraud_probability(...)` is called with above 4 features.
   - Output: `identity_validation_score` in `[0,1]`.

7. **Decision**
   - If score `< 0.5`:
     - `identity_status = Verified`
     - `can_transact = True`
     - API success (HTTP 201)
   - Else:
     - `identity_status = Rejected`
     - `can_transact = False`
     - API returns rejection payload (HTTP 403)

8. **Persistence**
   - User inserted into `users` table.
   - Identity event appended to blockchain-like `identity_registry` with hash chaining.

9. **Response payload**
   - Contains status, score %, explanations, per-feature pass/fail, and block metadata.


## 6) Flow 2 - Transaction Fraud Detection (4 Layers)

### Step-by-step execution (`POST /transaction`)

1. **Receive transaction payload**
   - Required: `user_id`, `transaction_type`, `amount`, `oldbalanceOrg`, `newbalanceOrig`
   - Optional: `recipient_id`

2. **User and eligibility checks**
   - User must exist.
   - `can_transact` must be true.
   - Otherwise returns `403` (`User not authorized to transact`).

3. **Layer 1: ML transaction fraud probability**
   - `calculate_fraud_details(transaction_data)` returns:
     - `ml_score` in `[0,1]`
     - explanation list (fraud indicators)

4. **Layer 2: Identity behavior score**
   - `get_identity_score(user_identifier)`
   - Uses precomputed profile by user-like identifier.

5. **Layer 3: Network propagation score**
   - `get_propagation_score(user_identifier, recipient_id)`
   - Measures indirect risk via network/fraud-linked relations.

6. **Layer 4: Registration identity validation score**
   - Reads `identity_validation_score` directly from user account record.

7. **Final weighted score (`services/risk_engine.py`)**
   - Formula:
   - `final_score = 0.4*ml + 0.2*identity_behavior + 0.2*propagation + 0.2*identity_validation`
   - Clamped to `[0,1]`
   - `risk_level` mapping:
     - `>= 0.8` -> `Critical`
     - `>= 0.6` -> `High`
     - `>= 0.3` -> `Medium`
     - else `Low`

8. **Final transaction decision**
   - If `final_score < 0.3` -> `approved`
   - Else if `< 0.6` -> `review`
   - Else -> `rejected`

9. **Persistence and return**
   - Saved to `transactions` table with all sub-scores and explanations.
   - Returned to frontend with breakdown and decision text.


## 7) Why Certain Scores Appear (Interpretation Guide)

If user sees fraud indicators but final decision is still Approved, this is expected behavior with weighted scoring.

Example:
- `ML = 0.02`, `Behavior = 0.50`, `Propagation = 0.0`, `IdentityValidation = 0.0`
- Final = `0.4*0.02 + 0.2*0.50 + 0.2*0 + 0.2*0 = 0.108`
- `10.8% < 30%` -> Approved

So:
- Indicator list shows **local warning signals**.
- Final decision uses **all four layers + weights + thresholds**.


## 8) Algorithms and Features Used

## A) Transaction Fraud Model (training script: `training/train_model.py`)
- **Algorithm:** `RandomForestClassifier`
  - `n_estimators=100`
  - `class_weight='balanced'`
  - `random_state=42`
- **Base + engineered features**
  - `amount`
  - `oldbalanceOrg`
  - `newbalanceOrig`
  - `balance_error = oldbalanceOrg - amount - newbalanceOrig`
  - `transaction_ratio = amount / (oldbalanceOrg + 1)`
  - one-hot `type_*` (`CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, `TRANSFER`)
- **Preprocessing choices**
  - Removes rows where both origin balances are zero (anti-memorization)
  - Balances classes via undersampling non-fraud
  - Adds small gaussian noise (0.1% std factor) to numeric fields

## B) Identity Behavior Profile (also from `train_model.py`)
- Per user (`nameOrig`) computes:
  - `freq` (transaction count)
  - `avg_amount`
  - `velocity = 1/(std(step)+1)` (burstiness proxy)
- Normalize each to `[0,1]`
- Weighted score:
  - `identity_score = 0.5*freq + 0.3*avg_amount + 0.2*velocity`
- Saved as profile dictionary (`identity_profiles.pkl`)

## C) Propagation/Network Profile (also from `train_model.py`)
- Per user (`nameOrig`) computes:
  - `fraud_history` (direct fraud involvement, max)
  - `connection_risk` (ever transacted with fraud-linked destination)
  - `connection_count` (normalized count of such connections)
- Weighted:
  - `propagation_score = 0.5*fraud_history + 0.3*connection_risk + 0.2*connection_count`
- Saved as profile dictionary (`propagation_profiles.pkl`)

## D) Identity Verification Model (`training/train_identity_model.py`)
- **Algorithm:** `RandomForestClassifier`
  - `n_estimators=100`
  - `max_depth=10`
  - `min_samples_split=5`
  - `min_samples_leaf=2`
  - `class_weight='balanced'`
- **Input features**
  - `pan_name_match`
  - `email_name_match`
  - `is_disposable_email`
  - `combined_mismatch_score`
- **Target**
  - `label` (`0` legit, `1` fraud/synthetic)


## 9) Frontend User Flows (Current UX)

### Registration page (`/registration`)
- Collects identity fields.
- Client-side validation mirrors backend format checks.
- Calls `registerUser()` -> `POST /register`.
- If rejected (HTTP 403), frontend still shows detailed verification results and explanations.

### Transaction page (`/transaction`)
- Collects user ID + transaction fields.
- Calls `submitTransaction()` -> `POST /transaction`.
- Renders:
  - final fraud score
  - risk level
  - layer-wise breakdown
  - explanation list

### Dashboard (`/`)
- Aggregates:
  - users summary
  - recent transactions
  - chain validity
  - risk distribution from transactions

### Blockchain page (`/blockchain`)
- Pulls `/identities` for identity registry list and chain-related stats.


## 10) Current Limitations (Important for Documentation Transparency)

1. **Login/auth session flow not implemented**
   - Flow says "User logs in", but current app uses manual `user_id`.

2. **Transaction chain persistence not implemented**
   - Transactions are stored in DB, not appended to blockchain-like chain.
   - Current chain tracks identity registration events.

3. **Model runtime module consistency gap**
   - Routes import `models.fraud_model` and `models.identity_model`, but these module files are not present in current repository snapshot.
   - Training scripts exist and produce `.pkl` artifacts, but serving-layer wrappers are expected/missing.

4. **Risk semantics mismatch in identity registry reporting**
   - Identity chain stores `risk_level` as `Verified/Rejected`, while distribution endpoint expects `Low/Medium/High/Critical`.

5. **Legacy route still present**
   - `/register` frontend route (`Register` page) coexists with newer `/registration` flow.


## 11) Suggested Documentation Diagram (Text)

Registration:
1. UI input -> validation -> `/register`
2. backend validation/sanitize/duplicate-check
3. identity feature extraction
4. identity RF prediction
5. threshold decision (`<0.5` pass)
6. store user + append identity chain block
7. return score + explanation + permission

Transaction:
1. UI input -> `/transaction`
2. user lookup + `can_transact` gate
3. compute ML + behavior + propagation + identity-validation
4. weighted final score + risk level
5. decision (approve/review/reject)
6. store transaction record
7. return breakdown + indicators


## 12) Quick Reference Formulas

- `balance_error = oldbalanceOrg - amount - newbalanceOrig`
- `transaction_ratio = amount / (oldbalanceOrg + 1)`
- `identity_score = 0.5*freq + 0.3*avg_amount + 0.2*velocity`
- `propagation_score = 0.5*fraud_history + 0.3*connection_risk + 0.2*connection_count`
- `final_score = 0.4*ml + 0.2*identity_behavior + 0.2*propagation + 0.2*identity_validation`


## 13) Conclusion

The current project implements a strong **multi-layer fraud detection architecture** suitable for academic/demo use, with clear separation between onboarding identity checks and post-onboarding transaction risk scoring. The scoring behavior and thresholds are internally consistent. For production-like readiness, missing authentication/session flow, transaction-chain logging, and model serving module alignment should be finalized.

