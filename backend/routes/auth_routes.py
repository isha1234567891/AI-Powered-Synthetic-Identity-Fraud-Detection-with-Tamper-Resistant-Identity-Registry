from flask import Blueprint, request, jsonify
from blockchain.registry import Registry
from services.identity_service import create_identity_hash
from services.verification_service import verify_face, generate_device_id, generate_did
from models.fraud_model import calculate_fraud_details, get_identity_score, get_propagation_score
from models.identity_model import get_identity_fraud_probability
from services.identity_features import compute_all_identity_features
from services.risk_engine import compute_final_score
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
import time

# Blueprint MUST be defined before using @auth_bp.route
auth_bp = Blueprint("auth", __name__)
registry = Registry()

def build_transaction_data(data):
    """Extract PaySim transaction fields from request, with safe defaults.
    oldbalanceDest and newbalanceDest are excluded to avoid data leakage.
    """
    return {
        "type": data.get("transaction_type", "PAYMENT"),
        "amount": float(data.get("amount", 0)),
        "oldbalanceOrg": float(data.get("oldbalanceOrg", 0)),
        "newbalanceOrig": float(data.get("newbalanceOrig", 0)),
        "recipient_id": data.get("recipient_id", ""),
    }

@auth_bp.route("/register", methods=["POST"])
def register():
    """Register new user with identity verification only (no transaction data, no face verification)"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"message": "Request body is required"}), 400

        # Extract identity fields only
        name = data.get("name")
        pan = data.get("pan")
        phone = data.get("phone")
        email = data.get("email")
        ip_address = data.get("ip_address")

        # Check required fields
        if not name or not pan or not phone or not email or not ip_address:
            return jsonify({"message": "Missing required fields"}), 400

        # Validate inputs
        validation_errors = []
        
        if not validate_name(name):
            validation_errors.append("Name must be 2-100 characters, letters and spaces only")
        if not validate_pan(pan):
            validation_errors.append("PAN must be exactly 10 alphanumeric characters")
        if not validate_phone(phone):
            validation_errors.append("Phone must be 10-15 digits")
        if not validate_email(email):
            validation_errors.append("Invalid email format")
        if not validate_ip_address(ip_address):
            validation_errors.append("Invalid IP address format")
        
        if validation_errors:
            for error in validation_errors:
                log_validation_error("registration", data, error)
            return jsonify({"message": "Validation failed", "errors": validation_errors}), 400
        
        # Sanitize inputs
        name = sanitize_string(name, max_length=100, allow_special=False)
        pan = sanitize_string(pan, max_length=10, allow_special=False).upper()
        phone = sanitize_string(phone, max_length=15, allow_special=False)
        email = sanitize_string(email, max_length=100, allow_special=True)
        ip_address = sanitize_string(ip_address, max_length=15, allow_special=True)

        # Step 3: Generate device_id from request
        try:
            device_id = generate_device_id(request)
        except Exception as e:
            return jsonify({"message": "Device ID generation failed", "error": str(e)}), 400

        # Check for duplicate email, phone, or PAN
        if registry.db.get_user_by_email(email):
            return jsonify({"message": "Email already registered"}), 400
        if registry.db.get_user_by_phone(phone):
            return jsonify({"message": "Phone number already registered"}), 400
        if registry.db.get_user_by_pan(pan):
            return jsonify({"message": "PAN already registered"}), 400

        identity_hash = create_identity_hash(name, pan, phone)

        # Step 4: Generate DID (Distributed Identifier)
        try:
            did = generate_did(pan, email, phone, device_id)
        except Exception as e:
            return jsonify({"message": "DID generation failed", "error": str(e)}), 400

        # Identity Validation (Layer 4 - Synthetic Identity Detection)
        pan_match, email_match, is_disposable, mismatch_score = compute_all_identity_features(
            name, pan, email
        )
        
        identity_validation_score = get_identity_fraud_probability(
            pan_name_match=pan_match,
            email_name_match=email_match,
            is_disposable_email=is_disposable,
            combined_mismatch_score=mismatch_score
        )
        
        # Generate explanations
        identity_explanation = []
        if pan_match == 0:
            identity_explanation.append("PAN does not match surname")
        if email_match == 0:
            identity_explanation.append("Email does not contain name")
        if is_disposable == 1:
            identity_explanation.append("Disposable email detected")
        if mismatch_score == 1:
            identity_explanation.append("Multiple identity mismatches detected")
        
        if not identity_explanation:
            identity_explanation.append("All identity verification checks passed")

        # Decision: Approve if validation score < 50%
        if identity_validation_score < 0.5:
            identity_status = 'Verified'
            can_transact = True
            message = "Account created successfully"
        else:
            identity_status = 'Rejected'
            can_transact = False
            message = "Identity verification failed - suspicious identity detected"

        # Create user account
        user_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'pan': pan,
            'device_id': device_id,
            'ip_address': ip_address,
            'identity_hash': identity_hash,
            'identity_validation_score': identity_validation_score,
            'identity_status': identity_status,
            'can_transact': can_transact,
            'did': did
        }
        
        user_id = registry.db.create_user(user_data)

        # Add to blockchain (audit trail)
        registry.add_identity(
            identity_hash,
            pan,
            phone,
            email,
            device_id,
            ip_address,
            identity_status,
            identity_validation_score
        )

        log_registration(identity_hash, identity_status)

        return jsonify({
            "success": True,
            "message": message,
            "user_id": user_id,
            "identity_validation_score": round(identity_validation_score * 100, 2),
            "identity_status": identity_status,
            "identity_verification": {
                "pan_name_match": "Pass" if pan_match == 1 else "Fail",
                "email_name_match": "Pass" if email_match == 1 else "Fail",
                "disposable_email": "Detected" if is_disposable == 1 else "Not Detected",
                "overall_status": identity_status
            },
            "explanations": identity_explanation,
            "can_transact": can_transact,
            "device_id": device_id,
            "did": did,
            "blockchain": {
                "block_index": len(registry.chain),
                "timestamp": time.strftime('%Y-%m-%dT%H:%M:%S')
            }
        }), 201 if can_transact else 403
    
    except Exception as e:
        log_error("Registration", e)
        return jsonify({
            "success": False,
            "message": "Internal server error",
            "error": str(e)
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