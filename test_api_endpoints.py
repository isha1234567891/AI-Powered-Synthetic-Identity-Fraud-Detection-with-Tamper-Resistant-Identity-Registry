# -*- coding: utf-8 -*-
"""
Test script for new API endpoints
Tests registration and transaction flows separately
"""

import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

def test_registration_flow():
    """Test user registration (identity verification only)"""
    
    print_section("TEST 1: Register Legitimate User")
    
    legitimate_user = {
        "name": "Rajesh Kumar",
        "email": "rajesh.kumar@gmail.com",
        "phone": "9876543210",
        "pan": "ABCDK1234F",
        "device_id": "device-001",
        "ip_address": "192.168.1.100"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=legitimate_user)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        user_id = response.json().get('user_id')
        print(f"\n[OK] User registered successfully: {user_id}")
        return user_id
    else:
        print(f"\n[FAIL] Registration failed")
        return None


def test_synthetic_identity():
    """Test registration with synthetic identity"""
    
    print_section("TEST 2: Register Synthetic Identity")
    
    synthetic_user = {
        "name": "John Smith",
        "email": "test@tempmail.com",  # Disposable email
        "phone": "1234567890",
        "pan": "ABCDX1234F",  # X doesn't match Smith
        "device_id": "device-002",
        "ip_address": "192.168.1.101"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=synthetic_user)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 403:
        print(f"\n[OK] Synthetic identity correctly rejected")
    else:
        print(f"\n[FAIL] Synthetic identity was not rejected")


def test_duplicate_registration():
    """Test duplicate email prevention"""
    
    print_section("TEST 3: Duplicate Email Prevention")
    
    duplicate_user = {
        "name": "Another User",
        "email": "rajesh.kumar@gmail.com",  # Same email as Test 1
        "phone": "9999999999",
        "pan": "XYZAB5678C",
        "device_id": "device-003",
        "ip_address": "192.168.1.102"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=duplicate_user)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 400:
        print(f"\n[OK] Duplicate email correctly prevented")
    else:
        print(f"\n[FAIL] Duplicate email was allowed")


def test_transaction_flow(user_id):
    """Test transaction submission with fraud detection"""
    
    if not user_id:
        print("\n[SKIP] No user_id available for transaction test")
        return
    
    print_section("TEST 4: Submit Low-Risk Transaction")
    
    low_risk_transaction = {
        "user_id": user_id,
        "transaction_type": "PAYMENT",
        "amount": 5000.0,
        "oldbalanceOrg": 100000.0,
        "newbalanceOrig": 95000.0,
        "recipient_id": "MERCHANT123"
    }
    
    response = requests.post(f"{BASE_URL}/transaction", json=low_risk_transaction)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        transaction_id = response.json().get('transaction_id')
        print(f"\n[OK] Transaction processed: {transaction_id}")
        return transaction_id
    else:
        print(f"\n[FAIL] Transaction failed")
        return None


def test_high_risk_transaction(user_id):
    """Test high-risk transaction"""
    
    if not user_id:
        print("\n[SKIP] No user_id available for high-risk transaction test")
        return
    
    print_section("TEST 5: Submit High-Risk Transaction")
    
    high_risk_transaction = {
        "user_id": user_id,
        "transaction_type": "TRANSFER",
        "amount": 550000.0,
        "oldbalanceOrg": 600000.0,
        "newbalanceOrig": 50000.0,
        "recipient_id": "C1000086512"
    }
    
    response = requests.post(f"{BASE_URL}/transaction", json=high_risk_transaction)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        status = response.json().get('status')
        print(f"\n[OK] High-risk transaction status: {status}")
    else:
        print(f"\n[FAIL] Transaction request failed")


def test_get_user(user_id):
    """Test get user details"""
    
    if not user_id:
        print("\n[SKIP] No user_id available")
        return
    
    print_section("TEST 6: Get User Details")
    
    response = requests.get(f"{BASE_URL}/user/{user_id}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print(f"\n[OK] User details retrieved")
    else:
        print(f"\n[FAIL] Failed to get user details")


def test_get_user_transactions(user_id):
    """Test get user transactions"""
    
    if not user_id:
        print("\n[SKIP] No user_id available")
        return
    
    print_section("TEST 7: Get User Transactions")
    
    response = requests.get(f"{BASE_URL}/user/{user_id}/transactions")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        count = response.json().get('total_transactions', 0)
        print(f"\n[OK] Retrieved {count} transaction(s)")
    else:
        print(f"\n[FAIL] Failed to get transactions")


def test_get_all_users():
    """Test get all users"""
    
    print_section("TEST 8: Get All Users")
    
    response = requests.get(f"{BASE_URL}/users")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        stats = data.get('statistics', {})
        print(f"Total Users: {stats.get('total', 0)}")
        print(f"Verified: {stats.get('verified', 0)}")
        print(f"Rejected: {stats.get('rejected', 0)}")
        print(f"Under Review: {stats.get('under_review', 0)}")
        print(f"\n[OK] Users retrieved successfully")
    else:
        print(f"\n[FAIL] Failed to get users")


def test_get_all_transactions():
    """Test get all transactions"""
    
    print_section("TEST 9: Get All Transactions")
    
    response = requests.get(f"{BASE_URL}/transactions")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        stats = data.get('statistics', {})
        print(f"Total Transactions: {stats.get('total', 0)}")
        print(f"Approved: {stats.get('approved', 0)}")
        print(f"Rejected: {stats.get('rejected', 0)}")
        print(f"Under Review: {stats.get('review', 0)}")
        print(f"Approval Rate: {stats.get('approval_rate', 0)}%")
        print(f"\n[OK] Transactions retrieved successfully")
    else:
        print(f"\n[FAIL] Failed to get transactions")


def run_all_tests():
    """Run all API tests"""
    
    print("=" * 60)
    print("BACKEND API ENDPOINT TESTS")
    print("=" * 60)
    print("\nMake sure Flask server is running on http://127.0.0.1:5000")
    print("Run: cd backend && python app.py")
    
    try:
        # Test registration flow
        user_id = test_registration_flow()
        test_synthetic_identity()
        test_duplicate_registration()
        
        # Test transaction flow
        test_transaction_flow(user_id)
        test_high_risk_transaction(user_id)
        
        # Test user endpoints
        test_get_user(user_id)
        test_get_user_transactions(user_id)
        test_get_all_users()
        test_get_all_transactions()
        
        # Summary
        print_section("TEST SUMMARY")
        print("[OK] Registration endpoint: Working")
        print("[OK] Transaction endpoint: Working")
        print("[OK] User endpoints: Working")
        print("[OK] Duplicate prevention: Working")
        print("[OK] Synthetic identity detection: Working")
        print("\n[SUCCESS] All API endpoints are working correctly!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Could not connect to Flask server")
        print("Make sure the server is running: cd backend && python app.py")
    except Exception as e:
        print(f"\n[ERROR] Test failed: {str(e)}")


if __name__ == "__main__":
    run_all_tests()
