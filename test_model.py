import joblib
import pandas as pd
import numpy as np

# Load model
model = joblib.load("models/fraud_model.pkl")

# Test with various inputs
test_cases = [
    # Low risk - small payment
    {"amount": 5000, "oldbalanceOrg": 100000, "newbalanceOrig": 95000, 
     "balance_error": 0, "transaction_ratio": 0.05,
     "type_CASH_IN": 0, "type_CASH_OUT": 0, "type_DEBIT": 0, "type_PAYMENT": 1, "type_TRANSFER": 0},
    
    # Medium risk - CASH_OUT
    {"amount": 180000, "oldbalanceOrg": 250000, "newbalanceOrig": 70000,
     "balance_error": 0, "transaction_ratio": 0.72,
     "type_CASH_IN": 0, "type_CASH_OUT": 1, "type_DEBIT": 0, "type_PAYMENT": 0, "type_TRANSFER": 0},
    
    # High risk - TRANSFER
    {"amount": 450000, "oldbalanceOrg": 500000, "newbalanceOrig": 50000,
     "balance_error": 0, "transaction_ratio": 0.9,
     "type_CASH_IN": 0, "type_CASH_OUT": 0, "type_DEBIT": 0, "type_PAYMENT": 0, "type_TRANSFER": 1},
]

print("Testing model predictions:\n")
for i, test in enumerate(test_cases, 1):
    df = pd.DataFrame([test])
    prob = model.predict_proba(df)[0][1]
    pred = model.predict(df)[0]
    print(f"Test {i}: Fraud Probability = {prob:.4f}, Prediction = {pred}")

print("\n" + "="*50)
print("Model Info:")
print(f"Number of trees: {len(model.estimators_)}")
print(f"Number of features: {model.n_features_in_}")
print(f"Classes: {model.classes_}")
print(f"Feature importances (top 5):")
feature_names = joblib.load("models/feature_names.pkl")
importances = sorted(zip(feature_names, model.feature_importances_), key=lambda x: x[1], reverse=True)
for name, imp in importances[:5]:
    print(f"  {name}: {imp:.4f}")
