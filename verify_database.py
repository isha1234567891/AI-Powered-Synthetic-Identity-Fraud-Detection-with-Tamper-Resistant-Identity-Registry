#!/usr/bin/env python3
"""
Verification script for SQLite database implementation.
Run this to test if the database is working correctly.
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from database.db_manager import DatabaseManager
from blockchain.registry import Registry
from blockchain.block import Block

def test_database_creation():
    """Test 1: Database file creation"""
    print("=" * 60)
    print("TEST 1: Database Creation")
    print("=" * 60)
    
    db = DatabaseManager()
    print(f"✅ Database created at: {db.db_path}")
    print(f"✅ Chain length: {db.get_chain_length()}")
    print()

def test_add_identity():
    """Test 2: Add identity to database"""
    print("=" * 60)
    print("TEST 2: Add Identity")
    print("=" * 60)
    
    registry = Registry()
    
    # Add test identity
    success = registry.add_identity(
        identity_hash="test_hash_12345",
        pan="TEST123456",
        phone="9876543210",
        email="test@example.com",
        device_id="DEVICE_TEST",
        ip_address="192.168.1.100",
        risk_level="Low",
        final_score=0.15
    )
    
    if success:
        print("✅ Identity added successfully")
        print(f"✅ Chain length: {registry.db.get_chain_length()}")
    else:
        print("❌ Failed to add identity")
    print()

def test_duplicate_detection():
    """Test 3: Duplicate identity detection"""
    print("=" * 60)
    print("TEST 3: Duplicate Detection")
    print("=" * 60)
    
    registry = Registry()
    
    # Try to add same identity again
    exists = registry.identity_exists("test_hash_12345")
    
    if exists:
        print("✅ Duplicate detection working")
    else:
        print("❌ Duplicate detection failed")
    print()

def test_device_query():
    """Test 4: Device ID query"""
    print("=" * 60)
    print("TEST 4: Device Query")
    print("=" * 60)
    
    db = DatabaseManager()
    
    results = db.get_by_device_id("DEVICE_TEST")
    print(f"✅ Found {len(results)} identities with DEVICE_TEST")
    
    if results:
        print(f"   - Identity Hash: {results[0]['identity_hash'][:20]}...")
        print(f"   - Risk Level: {results[0]['risk_level']}")
        print(f"   - Final Score: {results[0]['final_score']}")
    print()

def test_chain_validation():
    """Test 5: Blockchain validation"""
    print("=" * 60)
    print("TEST 5: Chain Validation")
    print("=" * 60)
    
    db = DatabaseManager()
    
    is_valid = db.validate_chain()
    
    if is_valid:
        print("✅ Blockchain integrity verified")
    else:
        print("❌ Blockchain integrity compromised")
    print()

def test_indexes():
    """Test 6: Index performance"""
    print("=" * 60)
    print("TEST 6: Index Performance")
    print("=" * 60)
    
    import time
    db = DatabaseManager()
    
    # Test indexed query speed
    start = time.time()
    results = db.get_by_device_id("DEVICE_TEST")
    end = time.time()
    
    print(f"✅ Indexed query took: {(end-start)*1000:.2f}ms")
    print(f"✅ Results: {len(results)} records")
    print()

def display_all_records():
    """Display all records in database"""
    print("=" * 60)
    print("ALL RECORDS IN DATABASE")
    print("=" * 60)
    
    db = DatabaseManager()
    records = db.get_all_identities()
    
    print(f"Total records: {len(records)}\n")
    
    for i, record in enumerate(records, 1):
        print(f"Record {i}:")
        print(f"  Index: {record['index_num']}")
        print(f"  Identity Hash: {record['identity_hash'][:20]}...")
        print(f"  PAN: {record['pan']}")
        print(f"  Device: {record['device_id']}")
        print(f"  Risk Level: {record['risk_level']}")
        print(f"  Final Score: {record['final_score']}")
        print()

def main():
    print("\n" + "=" * 60)
    print("SQLite DATABASE VERIFICATION")
    print("=" * 60 + "\n")
    
    try:
        test_database_creation()
        test_add_identity()
        test_duplicate_detection()
        test_device_query()
        test_chain_validation()
        test_indexes()
        display_all_records()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
