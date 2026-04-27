from flask import Blueprint, request, jsonify

from services.face_verification_service import verify_face
from services.signature_verification_service import verify_signature
from database.db_manager import DatabaseManager

db = DatabaseManager()

verification_bp = Blueprint("verification", __name__)

THRESHOLD = 0.6


@verification_bp.route("/final-verify", methods=["POST"])
def final_verify():
    try:
        data = request.json

        print("\n===== FINAL VERIFY DEBUG =====")
        print("RAW DATA:", data)

        user_id = data.get("user_id")
        face_image = data.get("face_image")
        signature_image = data.get("signature_image")

        print("user_id:", user_id)
        print("face_image present:", bool(face_image))
        print("signature_image present:", bool(signature_image))

        # ❗ Validate input
        if not user_id or not face_image or not signature_image:
            return jsonify({
                "success": False,
                "message": "Missing required fields"
            }), 400

        # 🧠 FIX: Clean base64 if frontend sends "data:image/..."
        if "," in face_image:
            face_image = face_image.split(",")[1]

        if "," in signature_image:
            signature_image = signature_image.split(",")[1]

        # ✅ Get user from DB
        user = db.get_user_by_id(user_id)
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404

        # ✅ Identity score
        identity_score = user.get("identity_validation_score", 0.0)
        print("identity_score:", identity_score)

        # 🔵 Face verification
        print("Calling face verification...")
        face_result = verify_face(user_id, face_image)
        print("face_result:", face_result)

        # 🟣 Signature verification
        signature_path = f"signature_data/{user_id}/reference.png"
        print("signature_path:", signature_path)

        signature_result = verify_signature(signature_image, signature_path)
        print("signature_result:", signature_result)

        # ❗ Handle errors from services
        if "error" in face_result or "error" in signature_result:
            return jsonify({
                "success": False,
                "face": face_result,
                "signature": signature_result
            }), 400

        # 🔥 Final Score Calculation
        final_score = (
            0.4 * identity_score +
            0.3 * face_result["score"] +
            0.3 * signature_result["score"]
        )

        final_score = round(final_score, 4)

        # ✅ Decision logic
        verified = (
            face_result["verified"] and
            signature_result["verified"] and
            final_score >= THRESHOLD
        )

        status = "VERIFIED" if verified else "REJECTED"

        print("final_score:", final_score)
        print("status:", status)

        # ✅ Final response
        return jsonify({
            "success": True,
            "identity": {
                "score": identity_score
            },
            "face": face_result,
            "signature": signature_result,
            "final_score": final_score,
            "status": status
        })

    except Exception as e:
        print(f"[Final Verify Error] {e}")
        return jsonify({
            "success": False,
            "message": "Internal server error"
        }), 500