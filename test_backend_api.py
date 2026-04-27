"""
Backend API Testing Script
Tests the 4-layer fraud detection system with various scenarios
"""

import requests
import json
from datetime import datetime

# API Configuration
BASE_URL = "http://localhost:5000"
REGISTER_ENDPOINT = f"{BASE_URL}/register"
VALIDATE_CHAIN_ENDPOINT = f"{BASE_URL}/validate-chain"
IDENTITIES_ENDPOINT = f"{BASE_URL}/identities"


def print_section(title):
    """Print formatted section header."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def print_response(response, test_name):
    """Print formatted API response."""
    print(f"\n[{test_name}]")
    print(f"Status Code: {response.status_code}")
    
    try:
        data = response.json()
        print(f"Response:")
        print(json.dumps(data, indent=2))
    except:
        print(f"Response Text: {response.text}")


def test_case_1_legitimate_identity():
    """Test Case 1: Legitimate Identity - Should be Low Risk"""
    print_section("TEST 1: LEGITIMATE IDENTITY (Low Risk)")
    
    payload = {
        "name": "Rajesh Kumar",
        "email": "rajesh.kumar@gmail.com",
        "phone": "9876543210",
        "pan": "ABCDK1234F",
        "device_id": "device-legit-001",
        "ip_address": "192.168.1.100",
        "user_id": "C1234567890",
        "transaction_type": "PAYMENT",
        "amount": 5000.00,
        "oldbalanceOrg": 100000.00,
        "newbalanceOrig": 95000.00,
        "recipient_id": "M9876543210"
    }
    
    print("\nRequest Payload:")
    print(json.dumps(payload, indent=2))
    
    response = requests.post(REGISTER_ENDPOINT, json=payload)
    print_response(response, "Legitimate Identity")
    
    return response


def test_case_2_synthetic_identity():
    """Test Case 2: Synthetic Identity - Should be High/Critical Risk"""
    print_section("TEST 2: SYNTHETIC IDENTITY (High/Critical Risk)")
    
    payload = {
        "name": "Fake User",
        "email": "random123@tempmail.com",
        "phone": "9999999999",
        "pan": "XYZPQ5678M",  # Q doesn't match 'User'
        "device_id": "device-fraud-999",
        "ip_address": "192.168.1.250",
        "user_id": "C1000036340",
        "transaction_type": "TRANSFER",
        "amount": 550000.00,
        "oldbalanceOrg": 600000.00,
        "newbalanceOrig": 50000.00,
        "recipient_id": "C1000086512"
    }
    
    print("\nRequest Payload:")
    print(json.dumps(payload, indent=2))
    
    response = requests.post(REGISTER_ENDPOINT, json=payload)
    print_response(response, "Synthetic Identity")
    
    return response


def test_case_3_partial_mismatch():
    """Test Case 3: Partial Mismatch - Should be Medium Risk"""
    print_section("TEST 3: PARTIAL MISMATCH (Medium Risk)")
    
    payload = {
        "name": "Priya Sharma",
        "email": "priya@yopmail.com",  # Disposable but name matches
        "phone": "9123456789",
        "pan": "LMNOS7890S",  # S matches 'Sharma'
        "device_id": "device-partial-456",
        "ip_address": "192.168.1.150",
        "user_id": "C5555666677",
        "transaction_type": "CASH_OUT",
        "amount": 180000.00,
        "oldbalanceOrg": 250000.00,
        "newbalanceOrig": 70000.00,
        "recipient_id": "M1234567890"
    }
    
    print("\nRequest Payload:")
    print(json.dumps(payload, indent=2))
    
    response = requests.post(REGISTER_ENDPOINT, json=payload)
    print_response(response, "Partial Mismatch")
    
    return response


def test_case_4_validation_errors():
    """Test Case 4: Validation Errors - Should return 400"""
    print_section("TEST 4: VALIDATION ERRORS")
    
    payload = {
        "name": "A",  # Too short
        "email": "invalid-email",  # Invalid format
        "phone": "123",  # Too short
        "pan": "ABC",  # Too short
        "device_id": "device-test",
        "ip_address": "999.999.999.999",  # Invalid IP
        "user_id": "TEST",
        "transaction_type": "PAYMENT",
        "amount": 1000.00,
        "oldbalanceOrg": 10000.00,
        "newbalanceOrig": 9000.00,
        "recipient_id": "M123"
    }
    
    print("\nRequest Payload:")
    print(json.dumps(payload, indent=2))
    
    response = requests.post(REGISTER_ENDPOINT, json=payload)
    print_response(response, "Validation Errors")
    
    return response


def test_case_5_duplicate_identity():
    """Test Case 5: Duplicate Identity - Should return 400"""
    print_section("TEST 5: DUPLICATE IDENTITY")
    
    # First registration
    payload = {
        "name": "Test Duplicate",
        "email": "test@example.com",
        "phone": "9876543210",
        "pan": "TESTD1234D",
        "device_id": "device-dup-001",
        "ip_address": "192.168.1.200",
        "user_id": "TESTDUP",
        "transaction_type": "PAYMENT",
        "amount": 1000.00,
        "oldbalanceOrg": 10000.00,
        "newbalanceOrig": 9000.00,
        "recipient_id": "M123"
    }
    
    print("\nFirst Registration:")
    response1 = requests.post(REGISTER_ENDPOINT, json=payload)
    print_response(response1, "First Registration")
    
    print("\nSecond Registration (Duplicate):")
    response2 = requests.post(REGISTER_ENDPOINT, json=payload)
    print_response(response2, "Duplicate Registration")
    
    return response2


def test_validate_blockchain():
    """Test blockchain validation endpoint"""
    print_section("TEST: BLOCKCHAIN VALIDATION")
    
    response = requests.get(VALIDATE_CHAIN_ENDPOINT)
    print_response(response, "Blockchain Validation")
    
    return response


def test_get_identities():
    """Test get all identities endpoint"""
    print_section("TEST: GET ALL IDENTITIES")
    
    response = requests.get(IDENTITIES_ENDPOINT)
    print_response(response, "Get All Identities")
    
    return response


def run_all_tests():
    """Run all test cases"""
    print("\n" + "="*70)
    print("  BACKEND API TESTING - 4-LAYER FRAUD DETECTION SYSTEM")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*70)
    
    try:
        # Test basic connectivity
        print("\nChecking API connectivity...")
        response = requests.get(f"{BASE_URL}/validate-chain", timeout=5)
        print(f"✓ API is reachable at {BASE_URL}")
    except requests.exceptions.ConnectionError:
        print(f"✗ ERROR: Cannot connect to {BASE_URL}")
        print("  Make sure the Flask backend is running:")
        print("  1. cd backend")
        print("  2. python app.py")
        return
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return
    
    # Run test cases
    results = []
    
    try:
        results.append(("Legitimate Identity", test_case_1_legitimate_identity()))
    except Exception as e:
        print(f"\n✗ Test 1 Failed: {e}")
    
    try:
        results.append(("Synthetic Identity", test_case_2_synthetic_identity()))
    except Exception as e:
        print(f"\n✗ Test 2 Failed: {e}")
    
    try:
        results.append(("Partial Mismatch", test_case_3_partial_mismatch()))
    except Exception as e:
        print(f"\n✗ Test 3 Failed: {e}")
    
    try:
        results.append(("Validation Errors", test_case_4_validation_errors()))
    except Exception as e:
        print(f"\n✗ Test 4 Failed: {e}")
    
    try:
        results.append(("Duplicate Identity", test_case_5_duplicate_identity()))
    except Exception as e:
        print(f"\n✗ Test 5 Failed: {e}")
    
    try:
        results.append(("Blockchain Validation", test_validate_blockchain()))
    except Exception as e:
        print(f"\n✗ Blockchain Test Failed: {e}")
    
    try:
        results.append(("Get Identities", test_get_identities()))
    except Exception as e:
        print(f"\n✗ Get Identities Test Failed: {e}")
    
    # Summary
    print_section("TEST SUMMARY")
    print(f"\nTotal Tests: {len(results)}")
    passed = sum(1 for _, r in results if r.status_code in [200, 400])
    print(f"Passed: {passed}")
    print(f"Failed: {len(results) - passed}")
    
    print("\nTest Results:")
    for name, response in results:
        status = "✓ PASS" if response.status_code in [200, 400] else "✗ FAIL"
        print(f"  {status} - {name} (Status: {response.status_code})")
    
    print("\n" + "="*70)
    print("  TESTING COMPLETED")
    print("="*70)


if __name__ == "__main__":
    run_all_tests()
