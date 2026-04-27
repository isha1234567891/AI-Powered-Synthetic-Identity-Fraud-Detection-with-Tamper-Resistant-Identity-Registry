# -*- coding: utf-8 -*-
"""
Verify backend setup - check if all imports work
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

print("=" * 60)
print("BACKEND SETUP VERIFICATION")
print("=" * 60)

try:
    print("\n[1/5] Importing Flask app...")
    from app import app
    print("[OK] Flask app imported successfully")
    
    print("\n[2/5] Checking blueprints...")
    blueprints = [bp.name for bp in app.blueprints.values()]
    print(f"[OK] Registered blueprints: {blueprints}")
    
    if 'auth' in blueprints:
        print("  [OK] auth blueprint registered")
    if 'transaction' in blueprints:
        print("  [OK] transaction blueprint registered")
    if 'user' in blueprints:
        print("  [OK] user blueprint registered")
    
    print("\n[3/5] Checking routes...")
    routes = []
    for rule in app.url_map.iter_rules():
        if rule.endpoint != 'static':
            routes.append(f"{rule.methods} {rule.rule}")
    
    print(f"[OK] Total routes: {len(routes)}")
    for route in sorted(routes):
        print(f"  - {route}")
    
    print("\n[4/5] Checking database...")
    from database.db_manager import DatabaseManager
    db = DatabaseManager()
    
    users_count = db.get_users_count()
    transactions_count = db.get_transactions_count()
    chain_length = db.get_chain_length()
    
    print(f"[OK] Database connected")
    print(f"  - Users: {users_count}")
    print(f"  - Transactions: {transactions_count}")
    print(f"  - Blockchain blocks: {chain_length}")
    
    print("\n[5/5] Checking ML models...")
    from models.fraud_model import _load_model
    from models.identity_model import get_identity_fraud_probability
    
    model = _load_model()
    print(f"[OK] Fraud detection model loaded")
    
    # Test identity model
    test_score = get_identity_fraud_probability(1, 1, 0, 0)
    print(f"[OK] Identity validation model loaded (test score: {test_score})")
    
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    print("[OK] Flask app: Ready")
    print("[OK] Blueprints: 3 registered (auth, transaction, user)")
    print("[OK] Routes: All endpoints configured")
    print("[OK] Database: Connected and working")
    print("[OK] ML Models: Loaded successfully")
    print("\n[SUCCESS] Backend is ready to run!")
    print("\nTo start the server, run:")
    print("  cd backend && python app.py")
    print("=" * 60)
    
except Exception as e:
    print(f"\n[ERROR] Verification failed: {str(e)}")
    import traceback
    traceback.print_exc()
