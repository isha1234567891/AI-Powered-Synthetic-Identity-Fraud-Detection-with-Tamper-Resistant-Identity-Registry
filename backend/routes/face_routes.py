"""
Face Verification Routes
========================
Exposes the following API endpoints:

  POST /verify-face              → Run face verification for a user
  POST /verify-face/upload-reference  → Upload a reference image for a user
  GET  /verify-face/users        → List users who have reference images
  GET  /verify-face/status       → Check if face_recognition library is available
"""

from flask import Blueprint, request, jsonify
from services.face_verification_service import (
    verify_face,
    save_reference_image,
    THRESHOLD,
)
from config.logging_config import log_error
import logging

logger = logging.getLogger("fraud_detection")

face_bp = Blueprint("face", __name__)


# ---------------------------------------------------------------------------
# POST /verify-face
# ---------------------------------------------------------------------------
@face_bp.route("/verify-face", methods=["POST"])
def verify_face_endpoint():
    """
    Verify a user's face against their stored reference images.

    Request JSON:
      {
        "user_id":   "USER_12345678",      (required)
        "image":     "<base64-string>",    (required) — front-facing image after liveness
        "threshold": 0.60                  (optional) — override default threshold
      }

    Response (200):
      {
        "success": true,
        "face_score": 0.78,
        "decision": "match",
        "threshold_used": 0.60,
        "comparisons_done": 3,
        "per_image_scores": [
          {"reference_image": "img1.jpg", "similarity": 0.78},
          ...
        ],
        "message": "Face verification passed — identity confirmed."
      }

    Response on error (400 / 404 / 503):
      { "success": false, "message": "...", "error": "..." }
    """
    try:
        # ---- Check library availability -------------------------------------
        if not FACE_RECOGNITION_AVAILABLE:
            return jsonify({
                "success": False,
                "message": (
                    "DeepFace library is not installed on the server. "
                    "Run: pip install deepface opencv-python"
                ),
                "error": "DEPENDENCY_MISSING"
            }), 503

        # ---- Parse request body --------------------------------------------
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "message": "Request body is required (JSON)"
            }), 400

        user_id = data.get("user_id", "").strip()
        image_base64 = data.get("image", "").strip()

        if not user_id:
            return jsonify({
                "success": False,
                "message": "Missing required field: user_id"
            }), 400

        if not image_base64:
            return jsonify({
                "success": False,
                "message": "Missing required field: image (base64-encoded)"
            }), 400

        # Optional threshold override (useful for tuning during development)
        try:
            threshold = float(data.get("threshold",THRESHOLD))
            if not (0.0 < threshold < 1.0):
                raise ValueError("threshold must be between 0 and 1")
        except (ValueError, TypeError) as exc:
            return jsonify({
                "success": False,
                "message": f"Invalid threshold value: {exc}"
            }), 400

        # ---- Run verification -----------------------------------------------
        result = verify_face(
            user_id=user_id,
            image_input=image_base64,
            threshold=threshold
        )

        # ---- Map result to HTTP status code ---------------------------------
        # decision="no_reference" → 404 (user has no stored face images)
        # success=False (decode errors) → 422
        # success=True → 200 regardless of match/mismatch
        if result.get("decision") == "no_reference":
            return jsonify(result), 404

        if not result.get("success") and result.get("decision") == "error":
            return jsonify(result), 503

        if not result.get("success"):
            return jsonify(result), 422

        return jsonify(result), 200

    except Exception as exc:
        log_error("FaceVerification", exc)
        return jsonify({
            "success": False,
            "message": "Internal server error during face verification",
            "error": str(exc)
        }), 500


# ---------------------------------------------------------------------------
# POST /verify-face/upload-reference
# ---------------------------------------------------------------------------
@face_bp.route("/verify-face/upload-reference", methods=["POST"])
def upload_reference_image():
    """
    Upload a reference face image for a user.
    Use this to enroll a user's face images before they can be verified.

    Request JSON:
      {
        "user_id":  "USER_12345678",    (required)
        "image":    "<base64-string>",  (required)
        "filename": "img1.jpg"          (optional — auto-generated if omitted)
      }

    Response (201):
      {
        "success": true,
        "user_id": "USER_12345678",
        "filename": "img1.jpg",
        "message": "Reference image saved as img1.jpg"
      }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "Request body is required"}), 400

        user_id = data.get("user_id", "").strip()
        image_base64 = data.get("image", "").strip()
        filename = data.get("filename", None)

        if not user_id:
            return jsonify({"success": False, "message": "Missing required field: user_id"}), 400
        if not image_base64:
            return jsonify({"success": False, "message": "Missing required field: image"}), 400

        # Basic security: prevent path traversal in user_id
        if ".." in user_id or "/" in user_id or "\\" in user_id:
            return jsonify({"success": False, "message": "Invalid user_id"}), 400

        result = save_reference_image(user_id, image_base64, filename)

        if result.get("success"):
            return jsonify(result), 201
        else:
            return jsonify(result), 500

    except Exception as exc:
        log_error("UploadReferenceImage", exc)
        return jsonify({
            "success": False,
            "message": "Internal server error",
            "error": str(exc)
        }), 500


# ---------------------------------------------------------------------------
# GET /verify-face/status
# ---------------------------------------------------------------------------
@face_bp.route("/verify-face/status", methods=["GET"])
def face_module_status():
    """
    Health check for the face verification module.
    Tells you if the face_recognition library is installed and ready.

    Response (200):
      {
        "face_recognition_available": true,
        "default_threshold": 0.60,
        "message": "Face verification module is ready."
      }
    """
    return jsonify({
        "face_recognition_available": FACE_RECOGNITION_AVAILABLE,
        "default_threshold": DEFAULT_THRESHOLD,
        "message": (
            "Face verification module is ready (DeepFace/Facenet)."
            if FACE_RECOGNITION_AVAILABLE
            else "DeepFace is not installed. Run: pip install deepface opencv-python"
        )
    }), 200
