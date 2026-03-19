#!/usr/bin/env python3
"""
Blockchain Validation Script
Verifies the integrity of the identity registry blockchain.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from database.db_manager import DatabaseManager
from blockchain.block import Block
import json

def validate_blockchain():
    """Validate the entire blockchain for tampering"""
    print("=" * 60)
    print("BLOCKCHAIN INTEGRITY VALIDATION")
    print("=" * 60)
    print()
    
    db = DatabaseManager()
    
    # Get all blocks
    blocks = db.get_all_identities()
    
    if not blocks:
        print("✅ Empty blockchain - nothing to validate")
        return True
    
    print(f"📊 Total blocks in chain: {len(blocks)}")
    print()
    
    # Validate first block
    print("Validating genesis block...")
    if blocks[0]['previous_hash'] != "0":
        print(f"❌ TAMPERING DETECTED: Genesis block has invalid previous_hash")
        print(f"   Expected: '0'")
        print(f"   Found: '{blocks[0]['previous_hash']}'")
        return False
    print("✅ Genesis block valid")
    print()
    
    # Validate chain links
    print("Validating chain links...")
    for i in range(1, len(blocks)):
        current = blocks[i]
        previous = blocks[i-1]
        
        if current['previous_hash'] != previous['current_hash']:
            print(f"❌ TAMPERING DETECTED at block {i}")
            print(f"   Block {i} previous_hash: {current['previous_hash']}")
            print(f"   Block {i-1} current_hash: {previous['current_hash']}")
            print(f"   Chain broken between blocks {i-1} and {i}")
            return False
        
        print(f"✅ Block {i} linked correctly")
    
    print()
    print("=" * 60)
    print("✅ BLOCKCHAIN INTEGRITY VERIFIED")
    print("=" * 60)
    print()
    print(f"All {len(blocks)} blocks validated successfully")
    print("No tampering detected")
    
    return True

def show_chain_stats():
    """Display blockchain statistics"""
    db = DatabaseManager()
    blocks = db.get_all_identities()
    
    if not blocks:
        print("No blocks in chain")
        return
    
    print()
    print("=" * 60)
    print("BLOCKCHAIN STATISTICS")
    print("=" * 60)
    print()
    print(f"Total Blocks: {len(blocks)}")
    print(f"First Block: {blocks[0]['timestamp']}")
    print(f"Last Block: {blocks[-1]['timestamp']}")
    print()
    
    # Risk level distribution
    risk_counts = {}
    for block in blocks:
        risk = block['risk_level']
        risk_counts[risk] = risk_counts.get(risk, 0) + 1
    
    print("Risk Level Distribution:")
    for risk, count in sorted(risk_counts.items()):
        percentage = (count / len(blocks)) * 100
        print(f"  {risk}: {count} ({percentage:.1f}%)")
    print()

def main():
    try:
        is_valid = validate_blockchain()
        show_chain_stats()
        
        if is_valid:
            sys.exit(0)
        else:
            sys.exit(1)
    
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
