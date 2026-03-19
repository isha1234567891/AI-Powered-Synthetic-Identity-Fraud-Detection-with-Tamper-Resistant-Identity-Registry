"""
Unit tests for database operations.
Tests SQLite database functionality and blockchain integrity.
"""

import sys
import os
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.db_manager import DatabaseManager
from blockchain.registry import Registry

@pytest.fixture
def test_db():
    """Create a temporary test database"""
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    db = DatabaseManager(temp_file.name)
    yield db
    # Cleanup
    os.unlink(temp_file.name)

@pytest.fixture
def test_registry():
    """Create a test registry with temporary database"""
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    registry = Registry()
    registry.db = DatabaseManager(temp_file.name)
    yield registry
    # Cleanup
    os.unlink(temp_file.name)

class TestDatabaseOperations:
    """Test database CRUD operations"""
    
    def test_add_identity(self, test_db):
        """Test adding identity to database"""
        block_data = {
            'index': 1,
            'timestamp': 1234567890.0,
            'identity_hash': 'test_hash_123',
            'previous_hash': '0',
            'current_hash': 'current_hash_123',
            'pan': 'TEST123456',
            'phone': '9876543210',
            'email': 'test@example.com',
            'device_id': 'DEVICE_001',
            'ip_address': '192.168.1.1',
            'risk_level': 'Low',
            'final_score': 0.15
        }
        
        success = test_db.add_identity(block_data)
        assert success == True
        assert test_db.get_chain_length() == 1
    
    def test_duplicate_detection(self, test_db):
        """Test duplicate identity detection"""
        block_data = {
            'index': 1,
            'timestamp': 1234567890.0,
            'identity_hash': 'duplicate_hash',
            'previous_hash': '0',
            'current_hash': 'hash_1',
            'pan': 'DUP1234567',
            'phone': '9876543210',
            'email': 'dup@example.com',
            'device_id': 'DEVICE_DUP',
            'ip_address': '192.168.1.1',
            'risk_level': 'Low',
            'final_score': 0.1
        }
        
        # Add first time
        test_db.add_identity(block_data)
        
        # Try to add again
        success = test_db.add_identity(block_data)
        assert success == False  # Should fail
    
    def test_device_query(self, test_db):
        """Test querying by device ID"""
        block_data = {
            'index': 1,
            'timestamp': 1234567890.0,
            'identity_hash': 'hash_device_test',
            'previous_hash': '0',
            'current_hash': 'hash_current',
            'pan': 'DEV1234567',
            'phone': '9876543210',
            'email': 'device@example.com',
            'device_id': 'DEVICE_QUERY_TEST',
            'ip_address': '192.168.1.1',
            'risk_level': 'Medium',
            'final_score': 0.5
        }
        
        test_db.add_identity(block_data)
        
        results = test_db.get_by_device_id('DEVICE_QUERY_TEST')
        assert len(results) == 1
        assert results[0]['device_id'] == 'DEVICE_QUERY_TEST'
        assert results[0]['risk_level'] == 'Medium'
    
    def test_chain_validation(self, test_db):
        """Test blockchain integrity validation"""
        # Add first block
        block1 = {
            'index': 1,
            'timestamp': 1234567890.0,
            'identity_hash': 'hash_1',
            'previous_hash': '0',
            'current_hash': 'current_1',
            'pan': 'PAN1234567',
            'phone': '9876543210',
            'email': 'test1@example.com',
            'device_id': 'DEVICE_1',
            'ip_address': '192.168.1.1',
            'risk_level': 'Low',
            'final_score': 0.1
        }
        test_db.add_identity(block1)
        
        # Add second block
        block2 = {
            'index': 2,
            'timestamp': 1234567891.0,
            'identity_hash': 'hash_2',
            'previous_hash': 'current_1',  # Links to previous
            'current_hash': 'current_2',
            'pan': 'PAN2234567',
            'phone': '9876543211',
            'email': 'test2@example.com',
            'device_id': 'DEVICE_2',
            'ip_address': '192.168.1.2',
            'risk_level': 'Low',
            'final_score': 0.2
        }
        test_db.add_identity(block2)
        
        # Validate chain
        is_valid = test_db.validate_chain()
        assert is_valid == True
    
    def test_get_recent_identities(self, test_db):
        """Test querying recent identities"""
        import time
        current_time = time.time()
        
        block_data = {
            'index': 1,
            'timestamp': current_time,
            'identity_hash': 'recent_hash',
            'previous_hash': '0',
            'current_hash': 'current_recent',
            'pan': 'REC1234567',
            'phone': '9876543210',
            'email': 'recent@example.com',
            'device_id': 'DEVICE_RECENT',
            'ip_address': '192.168.1.1',
            'risk_level': 'Low',
            'final_score': 0.1
        }
        
        test_db.add_identity(block_data)
        
        # Query last 300 seconds
        recent = test_db.get_recent_identities(300)
        assert len(recent) >= 1
