"""
Unit tests for API endpoints.
Tests end-to-end functionality of the fraud detection API.
"""

import sys
import os
import tempfile
import pytest
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import app
from database.db_manager import DatabaseManager

@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def valid_user_data():
    """Valid user registration data with unique values"""
    import random
    unique_id = random.randint(1000, 9999)  # 4 digits
    return {
        "name": "Test User",
        "pan": f"TEST{unique_id:06d}",  # TEST + 6 digits = 10 chars
        "phone": "9876543210",
        "email": f"test{unique_id}@gmail.com",
        "device_id": f"DEVICE_{unique_id}",
        "ip_address": f"192.168.{random.randint(1,254)}.{random.randint(1,254)}"
    }

class TestAPIEndpoints:
    """Test API endpoint functionality"""
    
    def test_register_success(self, client, valid_user_data):
        """Test successful user registration"""
        response = client.post(
            '/register',
            data=json.dumps(valid_user_data),
            content_type='application/json'
        )
        
        # Debug: print response if failed
        if response.status_code != 200:
            print(f"\nResponse: {response.data.decode()}")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'ml_score' in data
        assert 'identity_score' in data
        assert 'final_score' in data
        assert 'risk_level' in data
        assert data['risk_level'] in ['Low', 'Medium', 'High']
    
    def test_register_validation_error(self, client):
        """Test registration with invalid data"""
        invalid_data = {
            "name": "Test123",  # Invalid: contains numbers
            "pan": "SHORT",  # Invalid: too short
            "phone": "123",  # Invalid: too short
            "email": "not-an-email",  # Invalid format
            "device_id": "DEVICE_TEST",
            "ip_address": "999.999.999.999"  # Invalid IP
        }
        
        response = client.post(
            '/register',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'errors' in data
        assert len(data['errors']) > 0
    
    def test_register_missing_fields(self, client):
        """Test registration with missing required fields"""
        incomplete_data = {
            "name": "Test User",
            "pan": "TEST123456"
            # Missing other required fields
        }
        
        response = client.post(
            '/register',
            data=json.dumps(incomplete_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'message' in data
    
    def test_fraud_detection(self, client):
        """Test fraud detection for suspicious user"""
        import random
        unique_id = random.randint(1000, 9999)
        fraud_user = {
            "name": "Fraud User",
            "pan": f"FRAUD{unique_id:05d}",  # FRAUD + 5 digits = 10 chars
            "phone": "9999999999",
            "email": "scam@tempmail.com",  # Suspicious domain
            "device_id": f"FRAUD_{unique_id}",
            "ip_address": f"99.99.{random.randint(1,254)}.{random.randint(1,254)}"
        }
        
        response = client.post(
            '/register',
            data=json.dumps(fraud_user),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # Should detect suspicious email
        assert 'identity_reasons' in data
        assert any('email' in reason.lower() for reason in data['identity_reasons'])
        
        # Should have higher risk score
        assert data['identity_score'] > 0
    
    def test_network_propagation(self, client, valid_user_data):
        """Test network-based fraud propagation"""
        import random
        unique_id = random.randint(1000, 9999)
        
        # Register first user
        first_user = valid_user_data.copy()
        first_user['name'] = "First User"
        first_user['pan'] = f"FIRST{unique_id:05d}"  # 10 chars
        first_user['email'] = f"first{unique_id}@gmail.com"
        
        response1 = client.post(
            '/register',
            data=json.dumps(first_user),
            content_type='application/json'
        )
        assert response1.status_code == 200
        
        # Register second user with same device
        second_user = valid_user_data.copy()
        second_user['name'] = "Second User"
        second_user['pan'] = f"SECND{unique_id:05d}"  # 10 chars
        second_user['email'] = f"second{unique_id}@gmail.com"
        second_user['ip_address'] = "192.168.1.2"
        # Same device_id as first user
        
        response2 = client.post(
            '/register',
            data=json.dumps(second_user),
            content_type='application/json'
        )
        
        assert response2.status_code == 200
        data = json.loads(response2.data)
        
        # Should detect device reuse
        assert 'risk_propagation' in data
        assert data['risk_propagation']['device_match_count'] > 0
        assert any('device' in reason.lower() for reason in data['risk_propagation']['reasons'])

class TestAPIErrorHandling:
    """Test API error handling"""
    
    def test_invalid_json(self, client):
        """Test handling of invalid JSON"""
        response = client.post(
            '/register',
            data='invalid json',
            content_type='application/json'
        )
        
        # Should handle gracefully
        assert response.status_code in [400, 500]
    
    def test_empty_request(self, client):
        """Test handling of empty request"""
        response = client.post(
            '/register',
            data=json.dumps({}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
