"""
Verification Service Module
Provides face verification, device identification, and DID generation functions.
"""

import base64
import hashlib
import cv2
import numpy as np
import logging
from typing import Tuple, Optional


# Configure logger
logger = logging.getLogger('fraud_detection')

# Load Haarcascade classifier for face detection
FACE_CASCADE = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)


def verify_face(image_base64: str) -> bool:
    """
    Verify if an image contains at least one face using Haarcascade detector.
    
    Args:
        image_base64: Base64 encoded image string
    
    Returns:
        bool: True if at least one face detected, False otherwise
    
    Raises:
        ValueError: If image_base64 is invalid or cannot be decoded
        Exception: If face detection fails
    
    Examples:
        >>> image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        >>> verify_face(image_b64)
        False  # Blank image, no faces
    """
    try:
        # Validate input
        if not image_base64 or not isinstance(image_base64, str):
            raise ValueError("image_base64 must be a non-empty string")
        
        # Decode base64 to bytes
        try:
            image_data = base64.b64decode(image_base64)
        except Exception as e:
            raise ValueError(f"Failed to decode base64 image: {str(e)}")
        
        # Convert bytes to numpy array
        image_array = np.frombuffer(image_data, dtype=np.uint8)
        
        # Decode image using OpenCV
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        
        if image is None:
            raise ValueError("Failed to decode image data - invalid image format")
        
        # Convert to grayscale for face detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = FACE_CASCADE.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        # Return True if at least one face detected
        face_detected = len(faces) > 0
        
        # Log result
        if face_detected:
            logger.info(f"FACE VERIFICATION - SUCCESS | Faces detected: {len(faces)}")
        else:
            logger.warning("FACE VERIFICATION - FAILED | No faces detected in image")
        
        return face_detected
    
    except ValueError as e:
        logger.error(f"FACE VERIFICATION - ERROR | {str(e)}")
        raise ValueError(f"Face verification error: {str(e)}")
    except Exception as e:
        logger.error(f"FACE VERIFICATION - UNEXPECTED ERROR | {str(e)}")
        raise Exception(f"Unexpected error in face verification: {str(e)}")


def generate_device_id(request) -> str:
    """
    Generate unique device ID from IP address and User-Agent header.
    
    Args:
        request: Flask request object
    
    Returns:
        str: SHA256 hash of (IP + User-Agent)
    
    Raises:
        ValueError: If request is invalid or missing required data
        Exception: If device ID generation fails
    
    Examples:
        >>> from unittest.mock import Mock
        >>> mock_request = Mock()
        >>> mock_request.remote_addr = "192.168.1.1"
        >>> mock_request.headers = {"User-Agent": "Mozilla/5.0"}
        >>> device_id = generate_device_id(mock_request)
        >>> len(device_id)
        64  # SHA256 hex digest length
    """
    try:
        # Validate request object
        if not request:
            raise ValueError("Request object is required")
        
        # Extract IP address
        try:
            ip_address = request.remote_addr
            if not ip_address:
                raise ValueError("IP address not available in request")
        except AttributeError:
            raise ValueError("Request missing remote_addr attribute")
        
        # Extract User-Agent
        try:
            user_agent = request.headers.get('User-Agent', 'unknown')
            if not user_agent:
                user_agent = 'unknown'
        except AttributeError:
            user_agent = 'unknown'
        
        # Combine IP and User-Agent
        device_string = f"{ip_address}{user_agent}"
        
        # Generate SHA256 hash
        device_id = hashlib.sha256(device_string.encode('utf-8')).hexdigest()
        
        # Log success
        logger.info(f"DEVICE ID GENERATION - SUCCESS | IP: {ip_address} | Device ID: {device_id[:16]}...")
        
        return device_id
    
    except ValueError as e:
        logger.error(f"DEVICE ID GENERATION - ERROR | {str(e)}")
        raise ValueError(f"Device ID generation error: {str(e)}")
    except Exception as e:
        logger.error(f"DEVICE ID GENERATION - UNEXPECTED ERROR | {str(e)}")
        raise Exception(f"Unexpected error in device ID generation: {str(e)}")


def generate_did(pan: str, email: str, phone: str, device_id: str) -> str:
    """
    Generate Distributed Identifier (DID) from user credentials and device ID.
    
    Args:
        pan: PAN number (10 alphanumeric chars)
        email: Email address
        phone: Phone number
        device_id: Device identifier (typically SHA256 hash)
    
    Returns:
        str: SHA256 hash of concatenated inputs (DID string)
    
    Raises:
        ValueError: If any required parameter is missing or invalid
        Exception: If DID generation fails
    
    Examples:
        >>> did = generate_did(
        ...     pan="ABCDE1234F",
        ...     email="user@example.com",
        ...     phone="9876543210",
        ...     device_id="abc123def456..."
        ... )
        >>> len(did)
        64  # SHA256 hex digest length
    """
    try:
        # Validate inputs
        if not pan or not isinstance(pan, str):
            raise ValueError("PAN must be a non-empty string")
        if not email or not isinstance(email, str):
            raise ValueError("Email must be a non-empty string")
        if not phone or not isinstance(phone, str):
            raise ValueError("Phone must be a non-empty string")
        if not device_id or not isinstance(device_id, str):
            raise ValueError("Device ID must be a non-empty string")
        
        # Concatenate all inputs
        did_input = f"{pan}{email}{phone}{device_id}"
        
        # Generate SHA256 hash
        did = hashlib.sha256(did_input.encode('utf-8')).hexdigest()
        
        # Log success
        logger.info(f"DID GENERATION - SUCCESS | PAN: {pan[-4:] if len(pan) >= 4 else '****'} | DID: {did[:16]}...")
        
        return did
    
    except ValueError as e:
        logger.error(f"DID GENERATION - ERROR | {str(e)}")
        raise ValueError(f"DID generation error: {str(e)}")
    except Exception as e:
        logger.error(f"DID GENERATION - UNEXPECTED ERROR | {str(e)}")
        raise Exception(f"Unexpected error in DID generation: {str(e)}")
