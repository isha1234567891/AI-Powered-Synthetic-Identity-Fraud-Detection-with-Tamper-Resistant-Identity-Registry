"""
Identity Verification Helper Functions
Utilities for checking PAN-name match, email-name match, disposable emails, etc.
"""

# List of common disposable email domains
DISPOSABLE_DOMAINS = {
    'tempmail.com', 'guerrillamail.com', '10minutemail.com',
    'throwaway.email', 'mailinator.com', 'trashmail.com',
    'yopmail.com', 'fakeinbox.com', 'maildrop.cc', 'temp-mail.org',
    'getnada.com', 'emailondeck.com', 'sharklasers.com',
    'guerrillamailblock.com', 'pokemail.net', 'spam4.me'
}


def check_pan_name_match(name: str, pan: str) -> bool:
    """
    Check if PAN matches name.
    
    PAN format: ABCDE1234F
    - 5th character (index 4) should be first letter of last name
    
    Args:
        name: Full name (e.g., "John Doe")
        pan: PAN number (e.g., "ABCDD1234F")
    
    Returns:
        bool: True if PAN matches name, False otherwise
    
    Example:
        >>> check_pan_name_match("John Doe", "ABCDD1234F")
        True  # 'D' matches 'Doe'
        >>> check_pan_name_match("John Smith", "ABCDD1234F")
        False  # 'D' doesn't match 'Smith'
    """
    if not pan or len(pan) != 10:
        return False
    
    if not name or len(name.strip()) < 2:
        return False
    
    # Extract last name initial from PAN (5th character)
    pan_initial = pan[4].upper()
    
    # Extract last name from full name
    name_parts = name.strip().split()
    if len(name_parts) < 2:
        # Single name - use first character
        last_name_initial = name_parts[0][0].upper()
    else:
        # Multiple names - use last name
        last_name_initial = name_parts[-1][0].upper()
    
    return pan_initial == last_name_initial


def check_email_name_match(name: str, email: str) -> bool:
    """
    Check if email contains name.
    
    Args:
        name: Full name (e.g., "John Doe")
        email: Email address (e.g., "john.doe@example.com")
    
    Returns:
        bool: True if email contains name, False otherwise
    
    Example:
        >>> check_email_name_match("John Doe", "john.doe@example.com")
        True
        >>> check_email_name_match("John Doe", "random123@example.com")
        False
    """
    if not email or '@' not in email:
        return False
    
    if not name or len(name.strip()) < 2:
        return False
    
    # Extract local part of email (before @)
    email_local = email.split('@')[0].lower()
    
    # Remove special characters from email
    email_clean = email_local.replace('.', '').replace('_', '').replace('-', '')
    
    # Check full name (without spaces)
    name_clean = name.lower().replace(' ', '')
    if name_clean in email_clean:
        return True
    
    # Check individual name parts (first name, last name)
    name_parts = name.lower().split()
    for part in name_parts:
        if len(part) > 2 and part in email_clean:
            return True
    
    return False


def check_disposable_email(email: str) -> bool:
    """
    Check if email is from a disposable email provider.
    
    Args:
        email: Email address
    
    Returns:
        bool: True if disposable email, False otherwise
    
    Example:
        >>> check_disposable_email("test@tempmail.com")
        True
        >>> check_disposable_email("test@gmail.com")
        False
    """
    if not email or '@' not in email:
        return False
    
    domain = email.split('@')[1].lower()
    return domain in DISPOSABLE_DOMAINS


def calculate_mismatch_score(name: str, pan: str, email: str, phone: str) -> float:
    """
    Calculate overall identity mismatch score (0-1).
    Higher score indicates more suspicious identity.
    
    Weights:
    - PAN mismatch: 40%
    - Email mismatch: 30%
    - Disposable email: 20%
    - Phone issues: 10%
    
    Args:
        name: Full name
        pan: PAN number
        email: Email address
        phone: Phone number
    
    Returns:
        float: Mismatch score (0-1)
    
    Example:
        >>> calculate_mismatch_score("John Doe", "ABCDD1234F", "john@gmail.com", "1234567890")
        0.0  # Perfect match
        >>> calculate_mismatch_score("John Doe", "ABCXX1234F", "random@tempmail.com", "123")
        1.0  # Complete mismatch
    """
    score = 0.0
    
    # PAN mismatch (40% weight)
    if not check_pan_name_match(name, pan):
        score += 0.4
    
    # Email mismatch (30% weight)
    if not check_email_name_match(name, email):
        score += 0.3
    
    # Disposable email (20% weight)
    if check_disposable_email(email):
        score += 0.2
    
    # Phone format issues (10% weight)
    if not phone or len(phone.replace(' ', '').replace('-', '')) < 10:
        score += 0.1
    
    return round(score, 4)


# Testing
if __name__ == "__main__":
    print("="*60)
    print("IDENTITY VERIFICATION HELPERS - TESTING")
    print("="*60)
    
    # Test 1: PAN-Name Match
    print("\n[Test 1] PAN-Name Match:")
    print(f"  John Doe + ABCDD1234F: {check_pan_name_match('John Doe', 'ABCDD1234F')}")  # True
    print(f"  John Smith + ABCDD1234F: {check_pan_name_match('John Smith', 'ABCDD1234F')}")  # False
    
    # Test 2: Email-Name Match
    print("\n[Test 2] Email-Name Match:")
    print(f"  John Doe + john.doe@gmail.com: {check_email_name_match('John Doe', 'john.doe@gmail.com')}")  # True
    print(f"  John Doe + random123@gmail.com: {check_email_name_match('John Doe', 'random123@gmail.com')}")  # False
    
    # Test 3: Disposable Email
    print("\n[Test 3] Disposable Email:")
    print(f"  test@tempmail.com: {check_disposable_email('test@tempmail.com')}")  # True
    print(f"  test@gmail.com: {check_disposable_email('test@gmail.com')}")  # False
    
    # Test 4: Mismatch Score
    print("\n[Test 4] Mismatch Score:")
    score1 = calculate_mismatch_score("John Doe", "ABCDD1234F", "john.doe@gmail.com", "1234567890")
    print(f"  Perfect match: {score1}")  # 0.0
    
    score2 = calculate_mismatch_score("John Doe", "ABCXX1234F", "random@tempmail.com", "123")
    print(f"  Complete mismatch: {score2}")  # 1.0
    
    score3 = calculate_mismatch_score("John Doe", "ABCDD1234F", "random@tempmail.com", "1234567890")
    print(f"  Partial mismatch: {score3}")  # 0.5
    
    print("\n" + "="*60)
    print("TESTING COMPLETED")
    print("="*60)
