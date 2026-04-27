import base64
import cv2
import numpy as np
import os
from skimage.metrics import structural_similarity as ssim

THRESHOLD = 0.7
TARGET_SIZE = (256, 256)


def verify_signature(uploaded_image_base64, reference_image_path):
    """
    Verify signature similarity using SSIM.

    Args:
        uploaded_image_base64 (str): Base64-encoded uploaded signature
        reference_image_path (str): Path to stored reference signature

    Returns:
        dict: {
            "score": float (0-1),
            "verified": bool,
            "threshold": float,
            "error": optional
        }
    """
    try:
        # ✅ Handle base64 header (VERY IMPORTANT)
        if "," in uploaded_image_base64:
            uploaded_image_base64 = uploaded_image_base64.split(",")[1]

        # Decode base64 → image
        image_data = base64.b64decode(uploaded_image_base64)
        uploaded_np = np.frombuffer(image_data, dtype=np.uint8)
        uploaded_img = cv2.imdecode(uploaded_np, cv2.IMREAD_COLOR)

        if uploaded_img is None:
            return {
                "score": 0.0,
                "verified": False,
                "threshold": THRESHOLD,
                "error": "Invalid uploaded image"
            }

        # ✅ Check reference exists
        if not os.path.exists(reference_image_path):
            return {
                "score": 0.0,
                "verified": False,
                "threshold": THRESHOLD,
                "error": "Reference signature not found"
            }

        reference_img = cv2.imread(reference_image_path)

        if reference_img is None:
            return {
                "score": 0.0,
                "verified": False,
                "threshold": THRESHOLD,
                "error": "Failed to load reference image"
            }

        # Convert to grayscale
        uploaded_gray = cv2.cvtColor(uploaded_img, cv2.COLOR_BGR2GRAY)
        reference_gray = cv2.cvtColor(reference_img, cv2.COLOR_BGR2GRAY)

        # Resize to fixed size
        uploaded_resized = cv2.resize(uploaded_gray, TARGET_SIZE)
        reference_resized = cv2.resize(reference_gray, TARGET_SIZE)

        # Compute SSIM
        score, _ = ssim(uploaded_resized, reference_resized, full=True)

        # Normalize score (SSIM can be [-1,1])
        score = max(0.0, min(1.0, float(score)))

        verified = score >= THRESHOLD

        return {
            "score": round(score, 4),
            "verified": verified,
            "threshold": THRESHOLD
        }

    except Exception as e:
        print(f"Signature verification error: {e}")
        return {
            "score": 0.0,
            "verified": False,
            "threshold": THRESHOLD,
            "error": "Internal error during signature verification"
        }