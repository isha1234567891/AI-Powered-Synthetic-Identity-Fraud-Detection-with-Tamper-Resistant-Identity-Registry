import joblib
import numpy as np
import pandas as pd
import shap
import os
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from config.logging_config import log_error
except ImportError:
    # Fallback if logging not available
    def log_error(operation, error):
        print(f"ERROR in {operation}: {error}")

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'models', 'model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'models', 'scaler.pkl')
FEATURE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'models', 'feature_names.pkl')

try:
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    feature_names = joblib.load(FEATURE_PATH)
    explainer = shap.TreeExplainer(model)
except Exception as e:
    log_error("Model Loading", e)
    raise RuntimeError(f"Failed to load ML models: {str(e)}")

def calculate_fraud_details(transaction_features):
    try:
        # Create dataframe using original feature names
        df = pd.DataFrame([transaction_features], columns=feature_names)

        # Scale using dataframe
        features_scaled = scaler.transform(df)

        # Predict fraud probability
        prob = model.predict_proba(features_scaled)[0][1]

        # Compute SHAP values
        shap_values = explainer.shap_values(features_scaled)

        # Handle different SHAP output formats safely
        if isinstance(shap_values, list):
            shap_vals = shap_values[1][0]   # fraud class
        else:
            shap_vals = shap_values[0]

        # FORCE into 1D array
        shap_vals = np.array(shap_vals).flatten()

        # Handle binary classification (60 values = 30 features × 2 classes)
        if len(shap_vals) == len(feature_names) * 2:
            shap_vals = shap_vals[len(feature_names):]  # Take fraud class (second half)

        # Get top 3 important features
        top_indices = np.argsort(np.abs(shap_vals))[-3:][::-1]

        shap_explanation = []

        for idx in top_indices:
            idx = int(idx)
            shap_explanation.append({
                "feature": feature_names[idx],
                "impact": round(float(shap_vals[idx]), 5)
            })

        return float(prob), shap_explanation
    
    except Exception as e:
        log_error("Fraud Detection Calculation", e)
        # Return safe defaults on error
        return 0.0, [{"feature": "Error", "impact": 0.0}]