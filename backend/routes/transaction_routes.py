from flask import Blueprint, request, jsonify
from database.db_manager import DatabaseManager
from models.fraud_model import calculate_fraud_details, get_identity_score, get_propagation_score
from services.risk_engine import compute_final_score
from config.logging_config import log_error, log_fraud_attempt
import json

transaction_bp = Blueprint("transaction", __name__)
db = DatabaseManager()

@transaction_bp.route("/transaction", methods=["POST"])
def submit_transaction():
    """Process transaction with full fraud detection (4 layers)"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"message": "Request body is required"}), 400

        # Extract transaction fields
        user_id = data.get("user_id")
        transaction_type = data.get("transaction_type")
        amount = data.get("amount")
        oldbalanceOrg = data.get("oldbalanceOrg")
        newbalanceOrig = data.get("newbalanceOrig")
        recipient_id = data.get("recipient_id", "")

        # Validate required fields
        if not user_id or not transaction_type or amount is None or oldbalanceOrg is None or newbalanceOrig is None:
            return jsonify({"message": "Missing required fields"}), 400

        # Check if user exists
        user = db.get_user_by_id(user_id)
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Check if user can transact
        if not user['can_transact']:
            return jsonify({
                "message": "User not authorized to transact",
                "reason": f"Identity status: {user['identity_status']}"
            }), 403

        # Layer 1: ML Transaction Fraud Score
        transaction_data = {
            "type": transaction_type,
            "amount": float(amount),
            "oldbalanceOrg": float(oldbalanceOrg),
            "newbalanceOrig": float(newbalanceOrig)
        }
        ml_score, ml_explanation = calculate_fraud_details(transaction_data)

        # Layer 2: Identity Behavior Score
        # Use user's name as identifier for behavior profiling
        user_identifier = user['name'].replace(" ", "").upper()
        identity_score = get_identity_score(user_identifier)

        # Layer 3: Network Propagation Score
        propagation_score = get_propagation_score(user_identifier, recipient_id)

        # Layer 4: Identity Validation Score (from user account)
        identity_validation_score = user['identity_validation_score']

        # Calculate final fraud score (4-layer ensemble)
        final_score, risk_level = compute_final_score(
            ml_score,
            identity_score,
            propagation_score,
            identity_validation_score
        )

        # Decision logic
        if final_score < 0.3:
            status = 'approved'
            decision = 'Transaction approved - Low risk'
        elif final_score < 0.6:
            status = 'review'
            decision = 'Transaction flagged for manual review - Medium risk'
        else:
            status = 'rejected'
            decision = 'Transaction rejected - High risk detected'

        # Log fraud attempts
        if final_score >= 0.3:
            log_fraud_attempt(user_id, final_score, risk_level, ml_explanation)

        # Save transaction to database
        transaction_record = {
            'user_id': user_id,
            'transaction_type': transaction_type,
            'amount': float(amount),
            'oldbalanceOrg': float(oldbalanceOrg),
            'newbalanceOrig': float(newbalanceOrig),
            'recipient_id': recipient_id,
            'fraud_score': final_score,
            'risk_level': risk_level,
            'status': status,
            'ml_fraud_probability': ml_score,
            'identity_behavior_score': identity_score,
            'network_propagation_score': propagation_score,
            'identity_validation_score': identity_validation_score,
            'explanations': {
                'transaction_fraud': ml_explanation,
                'decision': decision
            }
        }

        transaction_id = db.add_transaction(transaction_record)

        return jsonify({
            "success": True,
            "message": "Transaction processed",
            "transaction_id": transaction_id,
            "status": status,
            "fraud_score": round(final_score * 100, 2),
            "risk_level": risk_level,
            "score_breakdown": {
                "ml_fraud_probability": round(ml_score * 100, 2),
                "identity_behavior_score": round(identity_score * 100, 2),
                "network_propagation_score": round(propagation_score * 100, 2),
                "identity_validation_score": round(identity_validation_score * 100, 2)
            },
            "explanations": {
                "transaction_fraud": ml_explanation,
                "decision": decision
            }
        }), 200

    except Exception as e:
        log_error("Transaction Processing", e)
        return jsonify({
            "success": False,
            "message": "Internal server error",
            "error": str(e)
        }), 500


@transaction_bp.route("/transaction/<transaction_id>", methods=["GET"])
def get_transaction(transaction_id):
    """Get transaction details by transaction_id"""
    try:
        transaction = db.get_transaction_by_id(transaction_id)
        
        if not transaction:
            return jsonify({"message": "Transaction not found"}), 404

        return jsonify({
            "success": True,
            "transaction": transaction
        }), 200

    except Exception as e:
        log_error("Get Transaction", e)
        return jsonify({
            "success": False,
            "message": "Error fetching transaction",
            "error": str(e)
        }), 500


@transaction_bp.route("/user/<user_id>/transactions", methods=["GET"])
def get_user_transactions(user_id):
    """Get all transactions for a specific user"""
    try:
        # Check if user exists
        user = db.get_user_by_id(user_id)
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Get limit from query params (default 100)
        limit = request.args.get('limit', 100, type=int)
        
        transactions = db.get_user_transactions(user_id, limit)

        return jsonify({
            "success": True,
            "user_id": user_id,
            "total_transactions": len(transactions),
            "transactions": transactions
        }), 200

    except Exception as e:
        log_error("Get User Transactions", e)
        return jsonify({
            "success": False,
            "message": "Error fetching transactions",
            "error": str(e)
        }), 500


@transaction_bp.route("/transactions", methods=["GET"])
def get_all_transactions():
    """Get all transactions with statistics"""
    try:
        limit = request.args.get('limit', 100, type=int)
        
        transactions = db.get_all_transactions(limit)
        stats = db.get_transaction_stats()

        return jsonify({
            "success": True,
            "transactions": transactions,
            "statistics": stats
        }), 200

    except Exception as e:
        log_error("Get All Transactions", e)
        return jsonify({
            "success": False,
            "message": "Error fetching transactions",
            "error": str(e)
        }), 500
