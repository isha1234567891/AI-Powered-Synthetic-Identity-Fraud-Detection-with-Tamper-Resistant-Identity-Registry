import os
import tempfile
import base64
import numpy as np
from deepface import DeepFace

# ── Config ─────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACE_DATA_DIR = os.path.join(BASE_DIR, "..", "face_data")

FACE_MODEL = "Facenet"
DISTANCE_METRIC = "cosine"
THRESHOLD = 0.6

# ──────────────────────────────────────────────────────


def _image_to_base64(image_path: str) -> str:
    """Convert image file to base64 string."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def verify_face(user_id: str, uploaded_image_base64: str) -> dict:
    """
    Face verification using DeepFace (1:1 verification).

    Args:
        user_id: User identifier
        uploaded_image_base64: Base64-encoded captured face

    Returns:
        {
            "score": float (0-1),
            "verified": bool,
            "threshold": float,
            "captured_image": base64,
            "reference_image": base64,
            "error": optional
        }
    """

    user_id = user_id.lower()
    tmp_path = None

    try:
        # ✅ Remove base64 header if present
        if "," in uploaded_image_base64:
            uploaded_image_base64 = uploaded_image_base64.split(",")[1]

        # Decode and save temporary image
        image_bytes = base64.b64decode(uploaded_image_base64)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
        tmp.write(image_bytes)
        tmp.close()
        tmp_path = tmp.name

        # Load reference image
        reference_path = os.path.join(FACE_DATA_DIR, user_id, "reference.jpg")

        if not os.path.exists(reference_path):
            return {
                "score": 0.0,
                "verified": False,
                "threshold": THRESHOLD,
                "error": f"Reference image not found for user '{user_id}'"
            }

        # DeepFace verification
        result = DeepFace.verify(
            img1_path=tmp_path,
            img2_path=reference_path,
            model_name=FACE_MODEL,
            distance_metric=DISTANCE_METRIC,
            enforce_detection=False,
        )

        # Convert distance → similarity
        distance = float(result["distance"])
        score = 1.0 - distance

        # Normalize score
        score = max(0.0, min(1.0, score))
        score = round(score, 4)

        verified = score >= THRESHOLD

        # Convert images to base64
        captured_base64 = _image_to_base64(tmp_path)
        reference_base64 = _image_to_base64(reference_path)

        return {
            "score": score,
            "verified": verified,
            "threshold": THRESHOLD,
            "captured_image": captured_base64,
            "reference_image": reference_base64
        }

    except Exception as e:
        print(f"[Face Verification Error] {e}")
        return {
            "score": 0.0,
            "verified": False,
            "threshold": THRESHOLD,
            "error": "Face verification failed"
        }

    finally:
        # Cleanup temp file
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def save_reference_image(user_id: str, image_base64: str):
    """
    Save reference face image for user.

    Always stores as:
    face_data/{user_id}/reference.jpg
    """

    try:
        user_id = user_id.lower()
        user_dir = os.path.join(FACE_DATA_DIR, user_id)
        os.makedirs(user_dir, exist_ok=True)

        # Remove base64 header if present
        if "," in image_base64:
            image_base64 = image_base64.split(",")[1]

        image_bytes = base64.b64decode(image_base64)

        save_path = os.path.join(user_dir, "reference.jpg")

        with open(save_path, "wb") as f:
            f.write(image_bytes)

        return {
            "success": True,
            "user_id": user_id,
            "path": save_path,
            "message": "Reference face image saved successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to save reference image"
        }