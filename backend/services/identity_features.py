"""
Identity Feature Computation Module
Modular functions to compute identity verification features for fraud detection
"""

import re
from typing import Tuple

# Comprehensive list of disposable email domains
DISPOSABLE_EMAIL_DOMAINS = {
    # Popular temporary email services
    'tempmail.com', 'temp-mail.org', 'temp-mail.io', 'temp-mail.net',
    'guerrillamail.com', 'guerrillamailblock.com', 'guerrillamail.net',
    '10minutemail.com', '10minutemail.net', '10minemail.com',
    'mailinator.com', 'mailinator2.com', 'mailinator.net',
    'throwaway.email', 'throwawaymail.com',
    'trashmail.com', 'trashmail.net', 'trash-mail.com',
    'yopmail.com', 'yopmail.net', 'yopmail.fr',
    'fakeinbox.com', 'fake-mail.com', 'fakemailgenerator.com',
    'maildrop.cc', 'maildrop.cf', 'maildrop.ga',
    'getnada.com', 'getairmail.com',
    'emailondeck.com', 'emailondeck.net',
    'sharklasers.com', 'grr.la',
    'pokemail.net', 'spam4.me', 'spambox.us',
    'dispostable.com', 'disposableemailaddresses.com',
    'mintemail.com', 'mytemp.email', 'tempinbox.com',
    'mohmal.com', 'anonbox.net', 'anonymbox.com',
    'burnermail.io', 'emailfake.com', 'hide.biz.st',
    'mailcatch.com', 'mailnesia.com', 'mailnull.com',
    'meltmail.com', 'moakt.com', 'mytrashmail.com',
    'no-spam.ws', 'nospam.ze.tc', 'nospamfor.us',
    'nowmymail.com', 'objectmail.com', 'obobbo.com',
    'oneoffemail.com', 'pookmail.com', 'proxymail.eu',
    'put2.net', 'quickinbox.com', 'rcpt.at',
    'recode.me', 'recursor.net', 'rtrtr.com',
    'safe-mail.net', 'safetymail.info', 'saynotospams.com',
    'selfdestructingmail.com', 'sendspamhere.com', 'shiftmail.com',
    'soodonims.com', 'spambog.com', 'spambox.info',
    'spamcannon.com', 'spamcannon.net', 'spamcon.org',
    'spamcorptastic.com', 'spamex.com', 'spamfree24.com',
    'spamgourmet.com', 'spamhole.com', 'spamify.com',
    'spaminator.de', 'spamkill.info', 'spaml.com',
    'spamobox.com', 'spamslicer.com', 'spamspot.com',
    'spamthis.co.uk', 'spamtrail.com', 'speed.1s.fr',
    'supergreatmail.com', 'supermailer.jp', 'suremail.info',
    'teleworm.com', 'teleworm.us', 'tempalias.com',
    'tempe-mail.com', 'tempemail.biz', 'tempemail.com',
    'tempemailaddress.com', 'tempinbox.co.uk', 'tempmail.it',
    'tempmail2.com', 'tempomail.fr', 'temporarily.de',
    'temporarioemail.com.br', 'temporaryemail.net', 'temporaryemail.us',
    'temporaryforwarding.com', 'temporaryinbox.com', 'thanksnospam.info',
    'thankyou2010.com', 'thisisnotmyrealemail.com', 'throwawayemailaddress.com',
    'tilien.com', 'tmailinator.com', 'tradermail.info',
    'trash2009.com', 'trashemail.de', 'trashymail.com',
    'trialmail.de', 'trillianpro.com', 'twinmail.de',
    'tyldd.com', 'uggsrock.com', 'upliftnow.com',
    'venompen.com', 'veryrealemail.com', 'viditag.com',
    'viewcastmedia.com', 'viewcastmedia.net', 'viewcastmedia.org',
    'webm4il.info', 'wegwerfadresse.de', 'wegwerfemail.de',
    'wegwerfmail.de', 'wegwerfmail.net', 'wegwerfmail.org',
    'wh4f.org', 'whyspam.me', 'willselfdestruct.com',
    'winemaven.info', 'wronghead.com', 'wuzup.net',
    'wuzupmail.net', 'xagloo.com', 'xemaps.com',
    'xents.com', 'xmaily.com', 'xoxy.net',
    'yapped.net', 'yeah.net', 'yopmail.gq',
    'yuurok.com', 'zehnminuten.de', 'zehnminutenmail.de',
    'zippymail.info', 'zoemail.com', 'zomg.info'
}


def compute_pan_name_match(name: str, pan: str) -> int:
    """
    Check if PAN's 5th character matches surname initial.
    
    PAN Format: ABCDE1234F
    - Position 5 (index 4) should be first letter of surname
    
    Args:
        name: Full name (e.g., "Rajesh Kumar")
        pan: PAN number (e.g., "ABCDK1234F")
    
    Returns:
        int: 1 if match, 0 if no match
    
    Examples:
        >>> compute_pan_name_match("Rajesh Kumar", "ABCDK1234F")
        1  # 'K' matches 'Kumar'
        >>> compute_pan_name_match("Rajesh Kumar", "ABCDX1234F")
        0  # 'X' doesn't match 'Kumar'
    """
    # Validate inputs
    if not name or not isinstance(name, str):
        return 0
    
    if not pan or not isinstance(pan, str) or len(pan) != 10:
        return 0
    
    # Clean and split name
    name = name.strip()
    if not name:
        return 0
    
    name_parts = name.split()
    
    # Extract surname (last word in name)
    if len(name_parts) < 2:
        # Single name - use first character
        surname_initial = name_parts[0][0].upper()
    else:
        # Multiple names - use last name's first character
        surname_initial = name_parts[-1][0].upper()
    
    # Extract 5th character from PAN (index 4)
    pan_char = pan[4].upper()
    
    # Check if they match
    return 1 if pan_char == surname_initial else 0


def compute_email_name_match(name: str, email: str) -> int:
    """
    Check if first name appears in email address.
    
    Args:
        name: Full name (e.g., "Rajesh Kumar")
        email: Email address (e.g., "rajesh.kumar@example.com")
    
    Returns:
        int: 1 if first name found in email, 0 otherwise
    
    Examples:
        >>> compute_email_name_match("Rajesh Kumar", "rajesh.kumar@gmail.com")
        1  # 'rajesh' found in email
        >>> compute_email_name_match("Rajesh Kumar", "random123@gmail.com")
        0  # 'rajesh' not found
    """
    # Validate inputs
    if not name or not isinstance(name, str):
        return 0
    
    if not email or not isinstance(email, str) or '@' not in email:
        return 0
    
    # Clean name
    name = name.strip()
    if not name:
        return 0
    
    # Extract first name
    name_parts = name.split()
    first_name = name_parts[0].lower()
    
    # Minimum length check (avoid matching single letters)
    if len(first_name) < 2:
        return 0
    
    # Extract email local part (before @)
    email_local = email.split('@')[0].lower()
    
    # Remove common separators from email
    email_clean = email_local.replace('.', '').replace('_', '').replace('-', '').replace('+', '')
    
    # Check if first name appears in email
    return 1 if first_name in email_clean else 0


def compute_is_disposable_email(email: str) -> int:
    """
    Check if email is from a disposable/temporary email provider.
    
    Args:
        email: Email address (e.g., "test@tempmail.com")
    
    Returns:
        int: 1 if disposable email, 0 otherwise
    
    Examples:
        >>> compute_is_disposable_email("test@tempmail.com")
        1  # Disposable
        >>> compute_is_disposable_email("test@gmail.com")
        0  # Not disposable
    """
    # Validate input
    if not email or not isinstance(email, str) or '@' not in email:
        return 0
    
    # Extract domain (after @)
    try:
        domain = email.split('@')[1].lower().strip()
    except IndexError:
        return 0
    
    # Check against disposable domains list
    return 1 if domain in DISPOSABLE_EMAIL_DOMAINS else 0


def compute_combined_mismatch_score(name: str, pan: str, email: str) -> int:
    """
    Compute binary mismatch score.
    Returns 1 if ANY mismatch exists, 0 if all checks pass.
    
    Args:
        name: Full name
        pan: PAN number
        email: Email address
    
    Returns:
        int: 1 if any mismatch, 0 if all match
    
    Examples:
        >>> compute_combined_mismatch_score("Rajesh Kumar", "ABCDK1234F", "rajesh@gmail.com")
        0  # All checks pass
        >>> compute_combined_mismatch_score("Rajesh Kumar", "ABCDX1234F", "random@tempmail.com")
        1  # Multiple mismatches
    """
    # Check PAN-name match
    pan_match = compute_pan_name_match(name, pan)
    
    # Check email-name match
    email_match = compute_email_name_match(name, email)
    
    # Check disposable email
    is_disposable = compute_is_disposable_email(email)
    
    # Return 1 if ANY check fails
    if pan_match == 0 or email_match == 0 or is_disposable == 1:
        return 1
    
    # All checks passed
    return 0


def compute_all_identity_features(name: str, pan: str, email: str) -> Tuple[int, int, int, int]:
    """
    Compute all identity verification features at once.
    
    Args:
        name: Full name
        pan: PAN number
        email: Email address
    
    Returns:
        Tuple[int, int, int, int]: (pan_name_match, email_name_match, 
                                     is_disposable_email, combined_mismatch_score)
    
    Example:
        >>> features = compute_all_identity_features("Rajesh Kumar", "ABCDK1234F", "rajesh@gmail.com")
        >>> print(features)
        (1, 1, 0, 0)  # All checks pass
    """
    pan_match = compute_pan_name_match(name, pan)
    email_match = compute_email_name_match(name, email)
    is_disposable = compute_is_disposable_email(email)
    mismatch_score = compute_combined_mismatch_score(name, pan, email)
    
    return pan_match, email_match, is_disposable, mismatch_score


def validate_identity_inputs(name: str, pan: str, email: str) -> Tuple[bool, str]:
    """
    Validate identity inputs before feature computation.
    
    Args:
        name: Full name
        pan: PAN number
        email: Email address
    
    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    
    Example:
        >>> is_valid, error = validate_identity_inputs("Rajesh Kumar", "ABCDK1234F", "test@gmail.com")
        >>> print(is_valid)
        True
    """
    # Validate name
    if not name or not isinstance(name, str) or len(name.strip()) < 2:
        return False, "Invalid name: must be at least 2 characters"
    
    # Validate PAN
    if not pan or not isinstance(pan, str):
        return False, "Invalid PAN: must be a string"
    
    if len(pan) != 10:
        return False, "Invalid PAN: must be exactly 10 characters"
    
    if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]$', pan.upper()):
        return False, "Invalid PAN: format must be ABCDE1234F"
    
    # Validate email
    if not email or not isinstance(email, str):
        return False, "Invalid email: must be a string"
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return False, "Invalid email: incorrect format"
    
    return True, ""


# Testing and examples
if __name__ == "__main__":
    print("="*70)
    print("IDENTITY FEATURE COMPUTATION - TESTING")
    print("="*70)
    
    # Test Case 1: Perfect Match
    print("\n[Test 1] Perfect Match - All Features Pass")
    name1 = "Rajesh Kumar"
    pan1 = "ABCDK1234F"
    email1 = "rajesh.kumar@gmail.com"
    
    print(f"  Name: {name1}")
    print(f"  PAN: {pan1}")
    print(f"  Email: {email1}")
    print(f"  Results:")
    print(f"    pan_name_match: {compute_pan_name_match(name1, pan1)}")
    print(f"    email_name_match: {compute_email_name_match(name1, email1)}")
    print(f"    is_disposable_email: {compute_is_disposable_email(email1)}")
    print(f"    combined_mismatch_score: {compute_combined_mismatch_score(name1, pan1, email1)}")
    
    # Test Case 2: Complete Mismatch
    print("\n[Test 2] Complete Mismatch - All Features Fail")
    name2 = "Priya Sharma"
    pan2 = "XYZPQ5678M"  # 'Q' doesn't match 'Sharma'
    email2 = "random123@tempmail.com"
    
    print(f"  Name: {name2}")
    print(f"  PAN: {pan2}")
    print(f"  Email: {email2}")
    print(f"  Results:")
    print(f"    pan_name_match: {compute_pan_name_match(name2, pan2)}")
    print(f"    email_name_match: {compute_email_name_match(name2, email2)}")
    print(f"    is_disposable_email: {compute_is_disposable_email(email2)}")
    print(f"    combined_mismatch_score: {compute_combined_mismatch_score(name2, pan2, email2)}")
    
    # Test Case 3: Partial Match
    print("\n[Test 3] Partial Match - Some Features Pass")
    name3 = "Amit Patel"
    pan3 = "LMNOP9876P"  # 'P' matches 'Patel'
    email3 = "random@yopmail.com"  # Disposable but no name match
    
    print(f"  Name: {name3}")
    print(f"  PAN: {pan3}")
    print(f"  Email: {email3}")
    print(f"  Results:")
    print(f"    pan_name_match: {compute_pan_name_match(name3, pan3)}")
    print(f"    email_name_match: {compute_email_name_match(name3, email3)}")
    print(f"    is_disposable_email: {compute_is_disposable_email(email3)}")
    print(f"    combined_mismatch_score: {compute_combined_mismatch_score(name3, pan3, email3)}")
    
    # Test Case 4: Using compute_all_identity_features
    print("\n[Test 4] Batch Computation - All Features at Once")
    name4 = "Sneha Reddy"
    pan4 = "QRSTR1234R"
    email4 = "sneha.reddy@outlook.com"
    
    print(f"  Name: {name4}")
    print(f"  PAN: {pan4}")
    print(f"  Email: {email4}")
    
    features = compute_all_identity_features(name4, pan4, email4)
    print(f"  All Features: {features}")
    print(f"    (pan_name_match, email_name_match, is_disposable_email, combined_mismatch_score)")
    
    # Test Case 5: Input Validation
    print("\n[Test 5] Input Validation")
    test_cases = [
        ("Rajesh Kumar", "ABCDK1234F", "rajesh@gmail.com"),
        ("A", "ABCDK1234F", "test@gmail.com"),  # Name too short
        ("Rajesh Kumar", "ABC123", "test@gmail.com"),  # Invalid PAN
        ("Rajesh Kumar", "ABCDK1234F", "invalid-email"),  # Invalid email
    ]
    
    for name, pan, email in test_cases:
        is_valid, error = validate_identity_inputs(name, pan, email)
        status = "VALID" if is_valid else f"INVALID: {error}"
        print(f"  {name[:15]:15s} | {pan:10s} | {email[:20]:20s} | {status}")
    
    print("\n" + "="*70)
    print("TESTING COMPLETED")
    print("="*70)
