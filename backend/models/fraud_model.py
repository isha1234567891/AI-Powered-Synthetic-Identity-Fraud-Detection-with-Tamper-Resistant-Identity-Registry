import joblib
import pandas as pd
import os

_model = None
_identity_profiles = None
_propagation_profiles = None


def _load_model():
    global _model
    if _model is None:
        model_path = os.path.join(os.path.dirname(__file__), "..", "..", "models", "fraud_model.pkl")
        abs_path = os.path.abspath(model_path)
        print(f"[DEBUG] Loading model from: {abs_path}")
        
        # Check if file exists and when it was modified
        if os.path.exists(abs_path):
            import time
            mod_time = os.path.getmtime(abs_path)
            mod_time_str = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mod_time))
            file_size = os.path.getsize(abs_path) / (1024 * 1024)  # MB
            print(f"[DEBUG] Model file last modified: {mod_time_str}")
            print(f"[DEBUG] Model file size: {file_size:.2f} MB")
        else:
            print(f"[ERROR] Model file not found at: {abs_path}")
        
        _model = joblib.load(abs_path)
        print(f"[DEBUG] Model loaded successfully")
    return _model


def _load_identity_profiles():
    global _identity_profiles
    if _identity_profiles is None:
        path = os.path.join(os.path.dirname(__file__), "..", "..", "models", "identity_profiles.pkl")
        _identity_profiles = joblib.load(os.path.abspath(path))
    return _identity_profiles


def _load_propagation_profiles():
    global _propagation_profiles
    if _propagation_profiles is None:
        path = os.path.join(os.path.dirname(__file__), "..", "..", "models", "propagation_profiles.pkl")
        _propagation_profiles = joblib.load(os.path.abspath(path))
    return _propagation_profiles


def _engineer_features(df):
    df["balance_error"] = df["oldbalanceOrg"] - df["amount"] - df["newbalanceOrig"]
    df["transaction_ratio"] = df["amount"] / (df["oldbalanceOrg"] + 1)

    # manually one-hot encode to avoid dtype issues with single-row inference
    for col in TYPE_COLS:
        t = col.replace("type_", "")
        df[col] = (df["type"] == t).astype(int)

    return df


TYPE_COLS = ["type_CASH_IN", "type_CASH_OUT", "type_DEBIT", "type_PAYMENT", "type_TRANSFER"]

# oldbalanceDest and newbalanceDest removed to avoid data leakage.
# type_risk removed — replaced with one-hot encoded type columns.
FEATURE_COLS = [
    "amount",
    "oldbalanceOrg",
    "newbalanceOrig",
    "balance_error",
    "transaction_ratio",
] + TYPE_COLS


def get_propagation_score(user_id: str, recipient_id: str = None) -> float:
    """
    Returns network-based propagation risk score (0-1) for a given user.
    Based on:
    1. Sender's fraud history and network connections (from profiles)
    2. Recipient's risk (if recipient is a known fraudster)
    
    Returns 0.0 (no known risk) if both sender and recipient are not found in profiles.
    """
    profiles = _load_propagation_profiles()
    
    # Check sender's historical network risk
    sender_risk = profiles.get(user_id, 0.0)
    print(f"[DEBUG] Sender {user_id} risk: {sender_risk}")  # Debug log
    
    # Check if recipient is a known fraudster
    recipient_risk = 0.0
    if recipient_id and recipient_id.strip():
        recipient_risk = profiles.get(recipient_id, 0.0)
        print(f"[DEBUG] Recipient {recipient_id} risk: {recipient_risk}")  # Debug log
    
    # Combine both signals:
    # - If sender has history, use their score
    # - If recipient is high-risk, flag the transaction
    # - Take the maximum (worst case scenario)
    # - Weight recipient risk at 0.8 (sending to fraudster is strong signal)
    combined_risk = max(sender_risk, recipient_risk * 0.8)
    print(f"[DEBUG] Combined propagation risk: {combined_risk}")  # Debug log
    
    return round(float(combined_risk), 4)


def get_identity_score(user_id: str) -> float:
    """
    Returns identity risk score (0-1) for a given user based on
    behavioral patterns computed from the PaySim dataset.
    Returns 0.5 (neutral) if user is not found in profiles.
    """
    profiles = _load_identity_profiles()
    return round(float(profiles.get(user_id, 0.5)), 4)


def calculate_fraud_details(transaction_data: dict):
    """
    Args:
        transaction_data: dict with keys:
            amount, oldbalanceOrg, newbalanceOrig, type
    Returns:
        (ml_score, explanation)
        ml_score: float 0-1, higher = more fraudulent
        explanation: list of strings
    """
    try:
        model = _load_model()

        # Filter out non-ML fields (like recipient_id which is only for propagation)
        ml_data = {
            "type": transaction_data.get("type"),
            "amount": transaction_data.get("amount"),
            "oldbalanceOrg": transaction_data.get("oldbalanceOrg"),
            "newbalanceOrig": transaction_data.get("newbalanceOrig")
        }

        print(f"[DEBUG] ML Data: {ml_data}")  # Debug log

        df = pd.DataFrame([ml_data])
        df = _engineer_features(df)
        df = df[FEATURE_COLS]

        print(f"[DEBUG] Features shape: {df.shape}")  # Debug log
        print(f"[DEBUG] Features: {df.iloc[0].to_dict()}")  # Debug log

        prob = model.predict_proba(df)[0][1]  # probability of fraud

        print(f"[DEBUG] ML Probability: {prob}")  # Debug log

        explanation = []
        row = df.iloc[0]
        if transaction_data.get("type") in ["TRANSFER", "CASH_OUT"]:
            explanation.append(f"High-risk transaction type: {transaction_data.get('type')}")
        if abs(row["balance_error"]) > 1:
            explanation.append("Balance inconsistency detected after transaction")
        if row["transaction_ratio"] > 0.8:
            explanation.append("Transaction amount is large relative to available balance")
        if transaction_data.get("amount", 0) > 200000:
            explanation.append("Unusually high transaction amount")

        return round(float(prob), 4), explanation
    except Exception as e:
        print(f"[ERROR] calculate_fraud_details failed: {e}")
        import traceback
        traceback.print_exc()
        return 0.0, ["Error calculating fraud score"]
