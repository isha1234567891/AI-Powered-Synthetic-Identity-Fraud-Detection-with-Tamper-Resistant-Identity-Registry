import json
import os
from blockchain.block import Block
from database.db_manager import DatabaseManager

REGISTRY_FILE = "../data/registry.json"

class Registry:

    def __init__(self):
        # Use SQLite database
        self.db = DatabaseManager()
        # Keep chain property for backward compatibility
        self.chain = self.db.get_all_identities()

    def load_chain(self):
        """Load chain from database (for backward compatibility)."""
        return self.db.get_all_identities()

    def save_chain(self):
        """No-op for backward compatibility (DB auto-saves)."""
        pass

    def identity_exists(self, identity_hash):
        return self.db.identity_exists(identity_hash)

    def add_identity(self, identity_hash, pan, phone, email, device_id, ip_address, risk_level, final_score):
        try:
            # Get last block for previous_hash
            last_block = self.db.get_last_block()
            previous_hash = last_block['current_hash'] if last_block else "0"
            index = self.db.get_chain_length() + 1

            # Create new block
            new_block = Block(
                index=index,
                identity_hash=identity_hash,
                previous_hash=previous_hash
            )

            # Prepare block data
            block_data = new_block.__dict__.copy()
            block_data["pan"] = pan
            block_data["phone"] = phone
            block_data["email"] = email
            block_data["device_id"] = device_id
            block_data["ip_address"] = ip_address
            block_data["risk_level"] = risk_level
            block_data["final_score"] = final_score

            # Add to database
            success = self.db.add_identity(block_data)
            
            if success:
                # Update chain cache
                self.chain = self.db.get_all_identities()
            
            return success
        except Exception as e:
            print(f"Error adding identity to registry: {e}")
            return False  