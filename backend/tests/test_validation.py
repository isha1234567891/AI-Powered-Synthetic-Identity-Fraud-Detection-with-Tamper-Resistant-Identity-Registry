"""
Unit tests for input validation functions.
Tests security validation to prevent XSS, injection attacks.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from security.validation import (
    validate_email,
    validate_phone,
    validate_pan,
    validate_ip_address,
    validate_device_id,
    validate_name,
    sanitize_string
)

class TestEmailValidation:
    """Test email validation"""
    
    def test_validate_email_valid(self):
        """Test valid email formats"""
        assert validate_email("test@gmail.com") == True
        assert validate_email("user.name@example.co.uk") == True
        assert validate_email("test123@domain.com") == True
    
    def test_validate_email_invalid(self):
        """Test invalid email formats"""
        assert validate_email("not-an-email") == False
        assert validate_email("@example.com") == False
        assert validate_email("test@") == False
        assert validate_email("") == False

class TestPhoneValidation:
    """Test phone number validation"""
    
    def test_validate_phone_valid(self):
        """Test valid phone numbers"""
        assert validate_phone("9876543210") == True
        assert validate_phone("1234567890") == True
        assert validate_phone("123-456-7890") == True  # With separators
    
    def test_validate_phone_invalid(self):
        """Test invalid phone numbers"""
        assert validate_phone("123") == False  # Too short
        assert validate_phone("abc1234567") == False  # Contains letters
        assert validate_phone("") == False

class TestPANValidation:
    """Test PAN validation"""
    
    def test_validate_pan_format(self):
        """Test PAN format validation"""
        assert validate_pan("ABCDE1234F") == True
        assert validate_pan("TEST123456") == True
        assert validate_pan("ABC") == False  # Too short
        assert validate_pan("ABCDE12345TOOLONG") == False  # Too long
        assert validate_pan("") == False

class TestIPValidation:
    """Test IP address validation"""
    
    def test_validate_ip_valid(self):
        """Test valid IP addresses"""
        assert validate_ip_address("192.168.1.1") == True
        assert validate_ip_address("10.0.0.1") == True
        assert validate_ip_address("255.255.255.255") == True
    
    def test_validate_ip_invalid(self):
        """Test invalid IP addresses"""
        assert validate_ip_address("999.999.999.999") == False
        assert validate_ip_address("192.168.1") == False
        assert validate_ip_address("not-an-ip") == False

class TestSanitization:
    """Test input sanitization"""
    
    def test_sanitize_xss_attack(self):
        """Test XSS attack prevention"""
        malicious = "<script>alert('xss')</script>"
        sanitized = sanitize_string(malicious)
        # HTML should be escaped, not removed
        assert "<" not in sanitized or "&lt;" in sanitized
        assert ">" not in sanitized or "&gt;" in sanitized
    
    def test_sanitize_sql_injection(self):
        """Test SQL injection prevention"""
        malicious = "'; DROP TABLE users; --"
        sanitized = sanitize_string(malicious)
        # Special characters should be removed
        assert ";" not in sanitized
