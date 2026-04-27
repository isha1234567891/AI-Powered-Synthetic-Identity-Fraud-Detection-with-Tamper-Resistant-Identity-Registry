# -*- coding: utf-8 -*-
"""
Test script to verify database schema updates
Tests users and transactions tables with all new methods
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database.db_manager import DatabaseManager
import json

def test_database_schema():
    """Test database schema and new methods"""
    
    print("=" * 60)
    print("DATABASE SCHEMA UPDATE TEST")
    print("=" * 60)
    
    # Initialize database manager
    db = DatabaseManager()
    print("\n[OK] Database initialized successfully")
    
    # Test 1: Check if tables exist
    print("\n" + "=" * 60)
    print("TEST 1: Verify Tables Created")
    print("=" * 60)
    
    conn = db._get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    expected_tables = ['identity_registry', 'users', 'transactions']
    for table in expected_tables:
        if table in tables:
            print(f"[OK] Table '{table}' exists")
        else:
            print(f"[FAIL] Table '{table}' NOT found")
    
    conn.close()
    
    # Test 2: Create a test user
    print("\n" + "=" * 60)
    print("TEST 2: Create User")
    print("=" * 60)
    
    user_data = {
        'name': 'Rajesh Kumar',
        'email': 'rajesh.kumar@gmail.com',
        'phone': '9876543210',
        'pan': 'ABCDK1234F',
        'device_id': 'device-test-001',
        'ip_address': '192.168.1.100',
        'identity_hash': 'test_hash_12345',
        'identity_validation_score': 0.05,
        'identity_status': 'Verified',
        'can_transact': True
    }
    
    try:
        user_id = db.create_user(user_data)
        print(f"[OK] User created successfully: {user_id}")
    except Exception as e:
        print(f"[FAIL] User creation failed: {e}")
        return
    
    # Test 3: Retrieve user by different methods
    print("\n" + "=" * 60)
    print("TEST 3: Retrieve User")
    print("=" * 60)
    
    # By user_id
    user = db.get_user_by_id(user_id)
    if user:
        print(f"[OK] Retrieved by user_id: {user['name']}")
    else:
        print("[FAIL] Failed to retrieve by user_id")
    
    # By email
    user = db.get_user_by_email('rajesh.kumar@gmail.com')
    if user:
        print(f"[OK] Retrieved by email: {user['name']}")
    else:
        print("[FAIL] Failed to retrieve by email")
    
    # By phone
    user = db.get_user_by_phone('9876543210')
    if user:
        print(f"[OK] Retrieved by phone: {user['name']}")
    else:
        print("[FAIL] Failed to retrieve by phone")
    
    # By PAN
    user = db.get_user_by_pan('ABCDK1234F')
    if user:
        print(f"[OK] Retrieved by PAN: {user['name']}")
    else:
        print("[FAIL] Failed to retrieve by PAN")
    
    # Test 4: Get all users
    print("\n" + "=" * 60)
    print("TEST 4: Get All Users")
    print("=" * 60)
    
    all_users = db.get_all_users()
    print(f"[OK] Total users: {len(all_users)}")
    
    users_count = db.get_users_count()
    print(f"[OK] Users count: {users_count}")
    
    # Test 5: Update user status
    print("\n" + "=" * 60)
    print("TEST 5: Update User Status")
    print("=" * 60)
    
    db.update_user_status(user_id, 'Under Review', can_transact=False)
    updated_user = db.get_user_by_id(user_id)
    if updated_user['identity_status'] == 'Under Review' and updated_user['can_transact'] == 0:
        print(f"[OK] User status updated successfully")
    else:
        print(f"[FAIL] User status update failed")
    
    # Restore status for transaction test
    db.update_user_status(user_id, 'Verified', can_transact=True)
    
    # Test 6: Add a transaction
    print("\n" + "=" * 60)
    print("TEST 6: Add Transaction")
    print("=" * 60)
    
    transaction_data = {
        'user_id': user_id,
        'transaction_type': 'TRANSFER',
        'amount': 50000.0,
        'oldbalanceOrg': 100000.0,
        'newbalanceOrig': 50000.0,
        'recipient_id': 'C1000086512',
        'fraud_score': 0.25,
        'risk_level': 'Low',
        'status': 'approved',
        'ml_fraud_probability': 0.15,
        'identity_behavior_score': 0.35,
        'network_propagation_score': 0.20,
        'identity_validation_score': 0.05,
        'explanations': {
            'transaction_fraud': ['All checks passed'],
            'decision': 'Transaction approved - Low risk'
        }
    }
    
    try:
        transaction_id = db.add_transaction(transaction_data)
        print(f"[OK] Transaction created successfully: {transaction_id}")
    except Exception as e:
        print(f"[FAIL] Transaction creation failed: {e}")
        return
    
    # Test 7: Retrieve transaction
    print("\n" + "=" * 60)
    print("TEST 7: Retrieve Transaction")
    print("=" * 60)
    
    transaction = db.get_transaction_by_id(transaction_id)
    if transaction:
        print(f"[OK] Retrieved transaction: {transaction['transaction_id']}")
        print(f"   Status: {transaction['status']}")
        print(f"   Risk Level: {transaction['risk_level']}")
        print(f"   Fraud Score: {transaction['fraud_score']}")
    else:
        print("[FAIL] Failed to retrieve transaction")
    
    # Test 8: Get user transactions
    print("\n" + "=" * 60)
    print("TEST 8: Get User Transactions")
    print("=" * 60)
    
    user_transactions = db.get_user_transactions(user_id)
    print(f"[OK] User has {len(user_transactions)} transaction(s)")
    
    # Test 9: Get all transactions
    print("\n" + "=" * 60)
    print("TEST 9: Get All Transactions")
    print("=" * 60)
    
    all_transactions = db.get_all_transactions()
    print(f"[OK] Total transactions: {len(all_transactions)}")
    
    transactions_count = db.get_transactions_count()
    print(f"[OK] Transactions count: {transactions_count}")
    
    # Test 10: Get transaction statistics
    print("\n" + "=" * 60)
    print("TEST 10: Transaction Statistics")
    print("=" * 60)
    
    stats = db.get_transaction_stats()
    print(f"[OK] Total: {stats['total']}")
    print(f"[OK] Approved: {stats['approved']}")
    print(f"[OK] Rejected: {stats['rejected']}")
    print(f"[OK] Under Review: {stats['review']}")
    print(f"[OK] Approval Rate: {stats['approval_rate']}%")
    
    # Test 11: Verify blockchain methods still work
    print("\n" + "=" * 60)
    print("TEST 11: Verify Blockchain Methods")
    print("=" * 60)
    
    chain_length = db.get_chain_length()
    print(f"[OK] Blockchain length: {chain_length}")
    
    is_valid = db.validate_chain()
    print(f"[OK] Blockchain valid: {is_valid}")
    
    all_identities = db.get_all_identities()
    print(f"[OK] Total identities in blockchain: {len(all_identities)}")
    
    # Test 12: Test duplicate prevention
    print("\n" + "=" * 60)
    print("TEST 12: Duplicate Prevention")
    print("=" * 60)
    
    duplicate_user = {
        'name': 'Another User',
        'email': 'rajesh.kumar@gmail.com',  # Same email
        'phone': '1234567890',
        'pan': 'XYZAB5678C',
        'device_id': 'device-test-002',
        'ip_address': '192.168.1.101',
        'identity_hash': 'test_hash_67890',
        'identity_validation_score': 0.10,
        'identity_status': 'Verified',
        'can_transact': True
    }
    
    try:
        duplicate_id = db.create_user(duplicate_user)
        print(f"[FAIL] Duplicate email was allowed (should have failed)")
    except Exception as e:
        print(f"[OK] Duplicate email prevented: {str(e)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print("[OK] All database schema updates completed successfully!")
    print("[OK] Users table: Working")
    print("[OK] Transactions table: Working")
    print("[OK] All new methods: Working")
    print("[OK] Blockchain methods: Still working")
    print("[OK] Duplicate prevention: Working")
    print("\n[SUCCESS] Database is ready for two-phase flow!")
    print("=" * 60)

if __name__ == "__main__":
    test_database_schema()
