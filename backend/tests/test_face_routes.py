"""
Face Verification API Tests
============================
Tests the /verify-face endpoints without requiring face_recognition to be installed.
Mocks the service layer so you can verify routing and request/response contracts.

Run from the backend/ directory:
    pytest tests/test_face_routes.py -v
"""

import json
import pytest
import sys
import os

# ── Ensure backend/ is in path ──────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


@pytest.fixture
def app():
    """Create Flask test app."""
    from app import app as flask_app
    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture
def client(app):
    """Create Flask test client."""
    return app.test_client()


# ===========================================================================
# GET /verify-face/status
# ===========================================================================

class TestFaceStatus:
    def test_status_returns_200(self, client):
        """Status endpoint should always return 200."""
        resp = client.get("/verify-face/status")
        assert resp.status_code == 200

    def test_status_has_expected_keys(self, client):
        """Response should include face_recognition_available and default_threshold."""
        resp = client.get("/verify-face/status")
        data = json.loads(resp.data)
        assert "face_recognition_available" in data
        assert "default_threshold" in data
        assert "message" in data

    def test_status_default_threshold_is_valid(self, client):
        """Default threshold should be a float between 0 and 1."""
        resp = client.get("/verify-face/status")
        data = json.loads(resp.data)
        threshold = data["default_threshold"]
        assert isinstance(threshold, float)
        assert 0.0 < threshold < 1.0


# ===========================================================================
# GET /verify-face/users
# ===========================================================================

class TestFaceUsers:
    def test_users_returns_200(self, client):
        """Users endpoint should always return 200."""
        resp = client.get("/verify-face/users")
        assert resp.status_code == 200

    def test_users_has_expected_structure(self, client):
        """Response should include users list and total_users count."""
        resp = client.get("/verify-face/users")
        data = json.loads(resp.data)
        assert "users" in data
        assert "total_users" in data
        assert isinstance(data["users"], list)
        assert isinstance(data["total_users"], int)

    def test_total_users_matches_list_length(self, client):
        """total_users should match the length of the users array."""
        resp = client.get("/verify-face/users")
        data = json.loads(resp.data)
        assert data["total_users"] == len(data["users"])


# ===========================================================================
# POST /verify-face  — Input Validation
# ===========================================================================

class TestVerifyFaceInputValidation:
    def test_missing_body_returns_400(self, client):
        """No JSON body should return 400."""
        resp = client.post("/verify-face", content_type="application/json")
        assert resp.status_code == 400

    def test_missing_user_id_returns_400(self, client):
        """Missing user_id should return 400."""
        resp = client.post(
            "/verify-face",
            data=json.dumps({"image": "abc123"}),
            content_type="application/json"
        )
        assert resp.status_code == 400
        data = json.loads(resp.data)
        assert "user_id" in data["message"]

    def test_missing_image_returns_400(self, client):
        """Missing image should return 400."""
        resp = client.post(
            "/verify-face",
            data=json.dumps({"user_id": "USER_12345678"}),
            content_type="application/json"
        )
        assert resp.status_code == 400
        data = json.loads(resp.data)
        assert "image" in data["message"]

    def test_invalid_threshold_returns_400(self, client):
        """Threshold outside (0, 1) should return 400."""
        resp = client.post(
            "/verify-face",
            data=json.dumps({
                "user_id": "USER_12345678",
                "image": "abc123",
                "threshold": 1.5      # invalid
            }),
            content_type="application/json"
        )
        assert resp.status_code == 400
        data = json.loads(resp.data)
        assert "threshold" in data["message"]

    def test_threshold_zero_returns_400(self, client):
        """Threshold of 0.0 should return 400 (must be > 0)."""
        resp = client.post(
            "/verify-face",
            data=json.dumps({
                "user_id": "USER_12345678",
                "image": "abc123",
                "threshold": 0.0
            }),
            content_type="application/json"
        )
        assert resp.status_code == 400


# ===========================================================================
# POST /verify-face/upload-reference — Input Validation
# ===========================================================================

class TestUploadReferenceValidation:
    def test_missing_body_returns_400(self, client):
        resp = client.post(
            "/verify-face/upload-reference",
            content_type="application/json"
        )
        assert resp.status_code == 400

    def test_missing_user_id_returns_400(self, client):
        resp = client.post(
            "/verify-face/upload-reference",
            data=json.dumps({"image": "abc123"}),
            content_type="application/json"
        )
        assert resp.status_code == 400
        data = json.loads(resp.data)
        assert "user_id" in data["message"]

    def test_missing_image_returns_400(self, client):
        resp = client.post(
            "/verify-face/upload-reference",
            data=json.dumps({"user_id": "USER_12345678"}),
            content_type="application/json"
        )
        assert resp.status_code == 400
        data = json.loads(resp.data)
        assert "image" in data["message"]

    def test_path_traversal_in_user_id_returns_400(self, client):
        """../etc/passwd style user_id should be rejected."""
        resp = client.post(
            "/verify-face/upload-reference",
            data=json.dumps({
                "user_id": "../etc/passwd",
                "image": "abc123"
            }),
            content_type="application/json"
        )
        assert resp.status_code == 400
        data = json.loads(resp.data)
        assert "Invalid user_id" in data["message"]

    def test_slash_in_user_id_returns_400(self, client):
        """Slash in user_id should be rejected."""
        resp = client.post(
            "/verify-face/upload-reference",
            data=json.dumps({
                "user_id": "USER/BAD",
                "image": "abc123"
            }),
            content_type="application/json"
        )
        assert resp.status_code == 400


# ===========================================================================
# Mock-based integration test (works even without face_recognition installed)
# ===========================================================================

class TestVerifyFaceWithMocks:
    def test_no_reference_images_returns_404(self, client, monkeypatch):
        """If user has no stored images, endpoint should return 404."""
        # Mock run_face_verification to simulate no reference images
        import services.face_verification_service as fvs

        def mock_verify(user_id, image_base64, threshold):
            return {
                "success": False,
                "face_score": 0.0,
                "decision": "no_reference",
                "threshold_used": threshold,
                "comparisons_done": 0,
                "per_image_scores": [],
                "message": f"No reference face images found for user '{user_id}'."
            }

        monkeypatch.setattr(fvs, "FACE_RECOGNITION_AVAILABLE", True)
        monkeypatch.setattr("routes.face_routes.run_face_verification", mock_verify)

        resp = client.post(
            "/verify-face",
            data=json.dumps({
                "user_id": "NONEXISTENT_USER",
                "image": "abc123base64"
            }),
            content_type="application/json"
        )
        assert resp.status_code == 404

    def test_successful_match_returns_200(self, client, monkeypatch):
        """Successful face match should return 200 with face_score and decision."""
        import services.face_verification_service as fvs

        def mock_verify(user_id, image_base64, threshold):
            return {
                "success": True,
                "face_score": 0.82,
                "decision": "match",
                "threshold_used": threshold,
                "comparisons_done": 3,
                "per_image_scores": [
                    {"reference_image": "img1.jpg", "similarity": 0.78},
                    {"reference_image": "img2.jpg", "similarity": 0.82},
                    {"reference_image": "img3.jpg", "similarity": 0.75},
                ],
                "message": "Face verification passed — identity confirmed."
            }

        monkeypatch.setattr(fvs, "FACE_RECOGNITION_AVAILABLE", True)
        monkeypatch.setattr("routes.face_routes.run_face_verification", mock_verify)

        resp = client.post(
            "/verify-face",
            data=json.dumps({
                "user_id": "USER_12345678",
                "image": "validbase64imagedata"
            }),
            content_type="application/json"
        )
        assert resp.status_code == 200
        data = json.loads(resp.data)
        assert data["success"] is True
        assert data["decision"] == "match"
        assert data["face_score"] == 0.82
        assert data["comparisons_done"] == 3
        assert "per_image_scores" in data

    def test_mismatch_returns_200_with_mismatch_decision(self, client, monkeypatch):
        """A mismatch is still a successful verification call — returns 200."""
        import services.face_verification_service as fvs

        def mock_verify(user_id, image_base64, threshold):
            return {
                "success": True,
                "face_score": 0.31,
                "decision": "mismatch",
                "threshold_used": threshold,
                "comparisons_done": 3,
                "per_image_scores": [],
                "message": "Face verification failed — similarity 0.31 is below threshold 0.60."
            }

        monkeypatch.setattr(fvs, "FACE_RECOGNITION_AVAILABLE", True)
        monkeypatch.setattr("routes.face_routes.run_face_verification", mock_verify)

        resp = client.post(
            "/verify-face",
            data=json.dumps({
                "user_id": "USER_12345678",
                "image": "impostor_base64_image"
            }),
            content_type="application/json"
        )
        assert resp.status_code == 200
        data = json.loads(resp.data)
        assert data["success"] is True
        assert data["decision"] == "mismatch"
        assert data["face_score"] < 0.60

    def test_custom_threshold_is_passed_through(self, client, monkeypatch):
        """Custom threshold in request should be forwarded to the service."""
        import services.face_verification_service as fvs
        captured = {}

        def mock_verify(user_id, image_base64, threshold):
            captured["threshold"] = threshold
            return {
                "success": True,
                "face_score": 0.75,
                "decision": "match",
                "threshold_used": threshold,
                "comparisons_done": 2,
                "per_image_scores": [],
                "message": "OK"
            }

        monkeypatch.setattr(fvs, "FACE_RECOGNITION_AVAILABLE", True)
        monkeypatch.setattr("routes.face_routes.run_face_verification", mock_verify)

        resp = client.post(
            "/verify-face",
            data=json.dumps({
                "user_id": "USER_12345678",
                "image": "somebase64",
                "threshold": 0.75
            }),
            content_type="application/json"
        )
        assert resp.status_code == 200
        assert captured["threshold"] == 0.75
