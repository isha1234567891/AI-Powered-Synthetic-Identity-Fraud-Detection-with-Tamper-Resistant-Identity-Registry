import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class DatabaseManager:
    """Manages SQLite database operations for the identity registry."""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'registry.db')
        
        self.db_path = db_path
        self._ensure_directory()
        self._init_database()
    
    def _ensure_directory(self):
        """Ensure database directory exists."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _get_connection(self):
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return conn
    
    def _init_database(self):
        """Initialize database schema."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Create identity_registry table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS identity_registry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                index_num INTEGER NOT NULL,
                timestamp REAL NOT NULL,
                identity_hash TEXT NOT NULL UNIQUE,
                previous_hash TEXT NOT NULL,
                current_hash TEXT NOT NULL,
                pan TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL,
                device_id TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                final_score REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for fast lookups
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_identity_hash ON identity_registry(identity_hash)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_device_id ON identity_registry(device_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_ip_address ON identity_registry(ip_address)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_pan ON identity_registry(pan)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_risk_level ON identity_registry(risk_level)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON identity_registry(timestamp)')
        
        conn.commit()
        conn.close()
    
    def add_identity(self, block_data: Dict) -> bool:
        """Add a new identity to the registry."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO identity_registry (
                    index_num, timestamp, identity_hash, previous_hash, current_hash,
                    pan, phone, email, device_id, ip_address, risk_level, final_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                block_data['index'],
                block_data['timestamp'],
                block_data['identity_hash'],
                block_data['previous_hash'],
                block_data['current_hash'],
                block_data['pan'],
                block_data['phone'],
                block_data['email'],
                block_data['device_id'],
                block_data['ip_address'],
                block_data['risk_level'],
                block_data['final_score']
            ))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            # Duplicate identity_hash
            return False
        except Exception as e:
            print(f"Error adding identity: {e}")
            return False
    
    def identity_exists(self, identity_hash: str) -> bool:
        """Check if identity hash already exists."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT 1 FROM identity_registry WHERE identity_hash = ? LIMIT 1', (identity_hash,))
        exists = cursor.fetchone() is not None
        
        conn.close()
        return exists
    
    def get_all_identities(self) -> List[Dict]:
        """Get all identities from registry."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM identity_registry ORDER BY index_num')
        rows = cursor.fetchall()
        
        conn.close()
        return [dict(row) for row in rows]
    
    def get_by_device_id(self, device_id: str) -> List[Dict]:
        """Get all identities using a specific device."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM identity_registry WHERE device_id = ?', (device_id,))
        rows = cursor.fetchall()
        
        conn.close()
        return [dict(row) for row in rows]
    
    def get_by_ip_address(self, ip_address: str) -> List[Dict]:
        """Get all identities using a specific IP address."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM identity_registry WHERE ip_address = ?', (ip_address,))
        rows = cursor.fetchall()
        
        conn.close()
        return [dict(row) for row in rows]
    
    def get_by_pan(self, pan: str) -> List[Dict]:
        """Get all identities using a specific PAN."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM identity_registry WHERE pan = ?', (pan,))
        rows = cursor.fetchall()
        
        conn.close()
        return [dict(row) for row in rows]
    
    def get_recent_identities(self, seconds: int = 300) -> List[Dict]:
        """Get identities created in the last N seconds."""
        import time
        cutoff_time = time.time() - seconds
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM identity_registry WHERE timestamp >= ?', (cutoff_time,))
        rows = cursor.fetchall()
        
        conn.close()
        return [dict(row) for row in rows]
    
    def get_last_block(self) -> Optional[Dict]:
        """Get the last block in the chain."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM identity_registry ORDER BY index_num DESC LIMIT 1')
        row = cursor.fetchone()
        
        conn.close()
        return dict(row) if row else None
    
    def get_chain_length(self) -> int:
        """Get the total number of blocks in the chain."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM identity_registry')
        result = cursor.fetchone()
        
        conn.close()
        return result['count'] if result else 0
    
    def validate_chain(self) -> bool:
        """Validate the integrity of the blockchain."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM identity_registry ORDER BY index_num')
        blocks = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        if not blocks:
            return True
        
        # Check first block
        if blocks[0]['previous_hash'] != "0":
            return False
        
        # Check chain integrity
        for i in range(1, len(blocks)):
            if blocks[i]['previous_hash'] != blocks[i-1]['current_hash']:
                return False
        
        return True
