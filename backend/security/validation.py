import re
import html
from typing import Optional

def sanitize_string(value: str, max_length: int = 100, allow_special: bool = False) -> str:
    """Sanitize string input to prevent XSS and injection attacks."""
    if not value:
        return ""
    
    # Convert to string and strip whitespace
    value = str(value).strip()
    
    # Remove HTML tags
    value = html.escape(value)
    
    # Remove null bytes
    value = value.replace('\x00', '')
    
    # If special chars not allowed, keep only alphanumeric and spaces
    if not allow_special:
        value = re.sub(r'[^a-zA-Z0-9\s\-_]', '', value)
    
    # Limit length
    return value[:max_length]


def validate_email(email: str) -> bool:
    """Validate email format."""
    if not email or len(email) > 100:
        return False
    
    # Basic email regex
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Validate phone number (10-15 digits only)."""
    if not phone:
        return False
    
    # Remove common separators
    phone_clean = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Check if only digits and correct length
    return phone_clean.isdigit() and 10 <= len(phone_clean) <= 15


def validate_pan(pan: str) -> bool:
    """Validate PAN format (alphanumeric, 10 characters)."""
    if not pan or len(pan) != 10:
        return False
    
    # PAN should be alphanumeric
    return pan.isalnum()


def validate_ip_address(ip: str) -> bool:
    """Validate IPv4 address format."""
    if not ip:
        return False
    
    # IPv4 pattern
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    
    # Check each octet is 0-255
    octets = ip.split('.')
    return all(0 <= int(octet) <= 255 for octet in octets)


def validate_device_id(device_id: str) -> bool:
    """Validate device ID (alphanumeric + hyphens/underscores, max 50 chars)."""
    if not device_id or len(device_id) > 50:
        return False
    
    # Allow alphanumeric, hyphens, underscores
    pattern = r'^[a-zA-Z0-9\-_]+$'
    return bool(re.match(pattern, device_id))


def validate_name(name: str) -> bool:
    """Validate name (letters and spaces only, 2-100 chars)."""
    if not name or len(name) < 2 or len(name) > 100:
        return False
    
    # Allow letters and spaces only
    pattern = r'^[a-zA-Z\s]+$'
    return bool(re.match(pattern, name))
