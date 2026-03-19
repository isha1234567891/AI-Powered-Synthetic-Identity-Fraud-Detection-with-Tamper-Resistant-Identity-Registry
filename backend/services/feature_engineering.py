import time
from blockchain.registry import Registry

def calculate_identity_details(name, pan, phone, email, device_id, ip_address):

    registry = Registry()
    reasons = []
    score = 0

    current_time = time.time()
    window_seconds = 300  # 5 minutes

    # PAN reuse - Use database query
    pan_reuse = len(registry.db.get_by_pan(pan))
    if pan_reuse > 1:
        score += min(pan_reuse * 0.3, 0.6)
        reasons.append(f"PAN reused {pan_reuse-1} previous time(s)")

    # Device reuse - Use database query
    device_reuse = len(registry.db.get_by_device_id(device_id))
    if device_reuse > 1:
        score += min(device_reuse * 0.2, 0.5)
        reasons.append(f"Device reused {device_reuse-1} previous time(s)")

    # IP reuse - Use database query
    ip_reuse = len(registry.db.get_by_ip_address(ip_address))
    if ip_reuse > 2:
        score += 0.2
        reasons.append("High IP reuse detected")

    # Velocity Detection - Use database query
    recent_accounts = registry.db.get_recent_identities(window_seconds)

    if len(recent_accounts) > 3:
        score += 0.3
        reasons.append("High account creation velocity detected")

    # Suspicious email
    suspicious_domains = ["tempmail.com", "fake.com", "spam.com"]

    if email.split("@")[-1] in suspicious_domains:
        score += 0.4
        reasons.append("Suspicious email domain detected")

    # Short phone
    if len(phone) < 10:
        score += 0.3
        reasons.append("Invalid or short phone number")

    return min(score, 1), reasons


def calculate_risk_propagation(device_id, ip_address):

    registry = Registry()
    reasons = []
    penalty = 0

    # Count reuse occurrences - Use database queries
    device_matches = registry.db.get_by_device_id(device_id)
    ip_matches = registry.db.get_by_ip_address(ip_address)

    # Risk level penalties
    risk_penalties = {
        "Critical": 0.4,
        "High": 0.3,
        "Medium": 0.2,
        "Low": 0.1
    }

    # Check device matches for high-risk connections
    if device_matches:
        count = len(device_matches)
        penalty += min(0.2 * count, 0.6)
        reasons.append(f"Device reused {count} previous time(s)")
        
        # Check risk levels of connected accounts
        for block in device_matches:
            risk_level = block.get("risk_level")
            if risk_level in risk_penalties:
                penalty += risk_penalties[risk_level]
                reasons.append(f"Connected to {risk_level} risk account via device")

    # Check IP matches for high-risk connections
    if ip_matches:
        if len(ip_matches) > 2:
            penalty += 0.15
            reasons.append(f"IP reused {len(ip_matches)} previous time(s)")
        
        # Check risk levels of connected accounts
        for block in ip_matches:
            risk_level = block.get("risk_level")
            if risk_level in risk_penalties:
                penalty += risk_penalties[risk_level]
                reasons.append(f"Connected to {risk_level} risk account via IP")

    # Cross-entity propagation: if same device links to multiple different identity hashes
    linked_identities = set(b.get("identity_hash") for b in device_matches + ip_matches)
    if len(linked_identities) > 1:
        penalty += 0.1
        reasons.append("Device/IP links multiple identities")

    penalty = min(penalty, 1)

    info = {
        "penalty": round(penalty, 4),
        "reasons": reasons,
        "device_match_count": len(device_matches),
        "ip_match_count": len(ip_matches)
    }

    return penalty, info