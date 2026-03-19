from flask import Blueprint, request, jsonify
from blockchain.registry import Registry
from services.identity_service import create_identity_hash
from models.fraud_model import calculate_fraud_details
from services.risk_engine import assign_risk_level
from services.feature_engineering import (
    calculate_identity_details,
    calculate_risk_propagation
)
from security.validation import (
    sanitize_string,
    validate_email,
    validate_phone,
    validate_pan,
    validate_ip_address,
    validate_device_id,
    validate_name
)
from config.logging_config import log_error, log_fraud_attempt, log_registration, log_validation_error
import numpy as np
import pandas as pd
import os

# Blueprint MUST be defined before using @auth_bp.route
auth_bp = Blueprint("auth", __name__)
registry = Registry()

def generate_synthetic_features():
    """Load a random transaction from the creditcard dataset for demo purposes.
    In production, these should come from actual real-time transaction data.
    """
    try:
        # Load dataset
        csv_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'creditcard.csv')
        
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"Dataset not found at {csv_path}")
        
        df = pd.read_csv(csv_path)
        
        # Select random transaction and drop the Class label
        random_transaction = df.sample(1).drop('Class', axis=1)
        
        # Convert to list
        features = random_transaction.values[0].tolist()
        
        return features
        
    except FileNotFoundError as e:
        log_error("CSV Loading", e)
        # Fallback: Generate basic features
        features = [0.0] * 30
        features[0] = np.random.uniform(0, 172792)  # Time
        for i in range(1, 29):  # V1-V28
            features[i] = np.random.normal(0, 1)
        features[29] = np.random.uniform(0, 500)  # Amount
        return features
        
    except Exception as e:
        log_error("Feature Generation", e)
        # Return safe defaults
        return [0.0] * 30

@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        data = request.json
        
        # Check if request body exists
        if not data:
            return jsonify({"message": "Request body is required"}), 400

        # Extract fields
        name = data.get("name")
        pan = data.get("pan")
        phone = data.get("phone")
        email = data.get("email")
        device_id = data.get("device_id")
        ip_address = data.get("ip_address")
        transaction_features = data.get("transaction_features")

        # Check required fields
        if not name or not pan or not phone or not email or not device_id or not ip_address:
            return jsonify({"message": "Missing required fields"}), 400

        # Validate and sanitize inputs
        validation_errors = []
        
        if not validate_name(name):
            validation_errors.append("Name must be 2-100 characters, letters and spaces only")
        
        if not validate_pan(pan):
            validation_errors.append("PAN must be exactly 10 alphanumeric characters")
        
        if not validate_phone(phone):
            validation_errors.append("Phone must be 10-15 digits")
        
        if not validate_email(email):
            validation_errors.append("Invalid email format")
        
        if not validate_device_id(device_id):
            validation_errors.append("Device ID must be alphanumeric (max 50 chars)")
        
        if not validate_ip_address(ip_address):
            validation_errors.append("Invalid IP address format")
        
        # Return validation errors if any
        if validation_errors:
            for error in validation_errors:
                log_validation_error("registration", data, error)
            return jsonify({
                "message": "Validation failed",
                "errors": validation_errors
            }), 400
        
        # Sanitize inputs
        name = sanitize_string(name, max_length=100, allow_special=False)
        pan = sanitize_string(pan, max_length=10, allow_special=False).upper()
        phone = sanitize_string(phone, max_length=15, allow_special=False)
        email = sanitize_string(email, max_length=100, allow_special=True)
        device_id = sanitize_string(device_id, max_length=50, allow_special=True)
        ip_address = sanitize_string(ip_address, max_length=15, allow_special=True)

        identity_hash = create_identity_hash(name, pan, phone)

        if registry.identity_exists(identity_hash):
            log_validation_error("duplicate_identity", identity_hash, "Identity already exists")
            return jsonify({"message": "Duplicate Identity Detected"}), 400

        # -------------------------------
        # 1️⃣ ML Transaction Fraud Score
        # -------------------------------
        # Validate or generate transaction features
        if transaction_features:
            if not isinstance(transaction_features, list) or len(transaction_features) != 30:
                return jsonify({"message": "transaction_features must be a list of 30 numeric values"}), 400
            try:
                transaction_features = [float(x) for x in transaction_features]
            except (ValueError, TypeError):
                return jsonify({"message": "transaction_features must contain numeric values"}), 400
        else:
            # Fallback: Generate realistic synthetic features for demo
            # In production, this should come from actual transaction data
            transaction_features = generate_synthetic_features()
        
        ml_score, ml_explanation = calculate_fraud_details(transaction_features)

        # -------------------------------
        # 2️⃣ Identity-Level Risk Score
        # -------------------------------
        identity_score, identity_reasons = calculate_identity_details(
            name, pan, phone, email, device_id, ip_address
        )

        # -------------------------------
        # 3️⃣ Hybrid Base Score
        # -------------------------------
        base_score = round(0.6 * ml_score + 0.4 * identity_score, 4)

        # -------------------------------
        # 4️⃣ Risk Propagation
        # -------------------------------
        from services.feature_engineering import calculate_risk_propagation

        propagation_penalty, propagation_info = calculate_risk_propagation(
            device_id, ip_address
        )

        final_score = min(base_score + propagation_penalty, 1)
        risk_level = assign_risk_level(final_score)

        # Log fraud attempts
        if final_score >= 0.3:
            all_reasons = identity_reasons + propagation_info.get('reasons', [])
            log_fraud_attempt(identity_hash, final_score, risk_level, all_reasons)

        # -------------------------------
        # 5️⃣ NOW Store In Registry
        # -------------------------------
        import time
        success = registry.add_identity(
            identity_hash,
            pan,
            phone,
            email,
            device_id,
            ip_address,
            risk_level,
            final_score
        )

        if not success:
            return jsonify({"message": "Failed to store identity"}), 500

        # Log successful registration
        log_registration(identity_hash, risk_level)

        return jsonify({
            "message": "Identity registered successfully",
            "identity_hash": identity_hash,
            "risk_level": risk_level,
            "fraud_score": final_score * 100,
            "ml_fraud_probability": 1 - ml_score,
            "identity_score": identity_score * 100,
            "risk_propagation_penalty": abs(propagation_penalty * 100),
            "shap_explanation": ml_explanation,
            "identity_reasons": identity_reasons,
            "network_reasons": propagation_info.get('reasons', []),
            "block_index": len(registry.chain),
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%S')
        })
    
    except Exception as e:
        log_error("Registration", e)
        return jsonify({
            "message": "Internal server error",
            "error": "An unexpected error occurred during registration"
        }), 500

@auth_bp.route("/validate-chain", methods=["GET"])
def validate_chain():
    """Validate blockchain integrity"""
    try:
        is_valid = registry.db.validate_chain()
        chain_length = registry.db.get_chain_length()
        
        if is_valid:
            return jsonify({
                "valid": True,
                "message": "Blockchain integrity verified",
                "chain_length": chain_length
            }), 200
        else:
            return jsonify({
                "valid": False,
                "message": "Blockchain integrity compromised - tampering detected",
                "chain_length": chain_length
            }), 200
    
    except Exception as e:
        log_error("Chain Validation", e)
        return jsonify({
            "valid": False,
            "message": "Error validating chain",
            "error": str(e)
        }), 500

@auth_bp.route("/identities", methods=["GET"])
def get_identities():
    """Get all identities with statistics"""
    try:
        identities = registry.db.get_all_identities()
        
        # Calculate risk distribution
        risk_distribution = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}
        for identity in identities:
            risk_level = identity.get('risk_level', 'Low')
            if risk_level in risk_distribution:
                risk_distribution[risk_level] += 1
        
        return jsonify({
            "identities": identities,
            "risk_distribution": risk_distribution,
            "total_count": len(identities)
        }), 200
    
    except Exception as e:
        log_error("Get Identities", e)
        return jsonify({
            "message": "Error fetching identities",
            "error": str(e)
        }), 500