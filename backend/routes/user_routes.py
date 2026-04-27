from flask import Blueprint, request, jsonify
from database.db_manager import DatabaseManager
from config.logging_config import log_error

user_bp = Blueprint("user", __name__)
db = DatabaseManager()

@user_bp.route("/user/<user_id>", methods=["GET"])
def get_user(user_id):
    """Get user details by user_id"""
    try:
        user = db.get_user_by_id(user_id)
        
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Remove sensitive fields if needed
        # user.pop('identity_hash', None)

        return jsonify({
            "success": True,
            "user": user
        }), 200

    except Exception as e:
        log_error("Get User", e)
        return jsonify({
            "success": False,
            "message": "Error fetching user",
            "error": str(e)
        }), 500


@user_bp.route("/users", methods=["GET"])
def get_all_users():
    """Get all users with statistics"""
    try:
        users = db.get_all_users()
        users_count = db.get_users_count()

        # Calculate statistics
        verified_count = sum(1 for u in users if u['identity_status'] == 'Verified')
        rejected_count = sum(1 for u in users if u['identity_status'] == 'Rejected')
        review_count = sum(1 for u in users if u['identity_status'] == 'Under Review')

        return jsonify({
            "success": True,
            "users": users,
            "statistics": {
                "total": users_count,
                "verified": verified_count,
                "rejected": rejected_count,
                "under_review": review_count
            }
        }), 200

    except Exception as e:
        log_error("Get All Users", e)
        return jsonify({
            "success": False,
            "message": "Error fetching users",
            "error": str(e)
        }), 500


@user_bp.route("/user/<user_id>/status", methods=["PUT"])
def update_user_status(user_id):
    """Update user verification status"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"message": "Request body is required"}), 400

        new_status = data.get("status")
        can_transact = data.get("can_transact")

        if not new_status:
            return jsonify({"message": "Status is required"}), 400

        # Check if user exists
        user = db.get_user_by_id(user_id)
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Update status
        db.update_user_status(user_id, new_status, can_transact)

        return jsonify({
            "success": True,
            "message": "User status updated successfully",
            "user_id": user_id,
            "new_status": new_status
        }), 200

    except Exception as e:
        log_error("Update User Status", e)
        return jsonify({
            "success": False,
            "message": "Error updating user status",
            "error": str(e)
        }), 500
