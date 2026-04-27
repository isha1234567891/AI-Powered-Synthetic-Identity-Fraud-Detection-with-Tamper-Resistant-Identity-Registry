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
        
        # Create identity_registry table (blockchain audit trail)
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
        
        # Create indexes for identity_registry
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_identity_hash ON identity_registry(identity_hash)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_device_id ON identity_registry(device_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_ip_address ON identity_registry(ip_address)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_pan ON identity_registry(pan)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_risk_level ON identity_registry(risk_level)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON identity_registry(timestamp)')
        
        # Create users table (account management)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL UNIQUE,
                pan TEXT NOT NULL UNIQUE,
                device_id TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                identity_hash TEXT NOT NULL UNIQUE,
                identity_validation_score REAL NOT NULL,
                identity_status TEXT NOT NULL,
                can_transact BOOLEAN NOT NULL DEFAULT 1,
                is_active BOOLEAN NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for users
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_user_id ON users(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_pan ON users(pan)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_identity_hash ON users(identity_hash)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_identity_status ON users(identity_status)')
        
        # Create transactions table (transaction history)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id TEXT NOT NULL UNIQUE,
                user_id TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                amount REAL NOT NULL,
                oldbalanceOrg REAL NOT NULL,
                newbalanceOrig REAL NOT NULL,
                recipient_id TEXT,
                fraud_score REAL NOT NULL,
                risk_level TEXT NOT NULL,
                status TEXT NOT NULL,
                ml_fraud_probability REAL NOT NULL,
                identity_behavior_score REAL NOT NULL,
                network_propagation_score REAL NOT NULL,
                identity_validation_score REAL NOT NULL,
                explanations TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Create indexes for transactions
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_transaction_id ON transactions(transaction_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_risk_level ON transactions(risk_level)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at)')
        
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
    
    # ==================== USER MANAGEMENT METHODS ====================
    
    def create_user(self, user_data: Dict) -> str:
        """Create new user account and return user_id."""
        import random
        import string
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Generate unique user_id
        while True:
            user_id = 'USER_' + ''.join(random.choices(string.digits, k=8))
            cursor.execute('SELECT 1 FROM users WHERE user_id = ?', (user_id,))
            if not cursor.fetchone():
                break
        
        try:
            cursor.execute('''
                INSERT INTO users (
                    user_id, name, email, phone, pan, device_id, ip_address,
                    identity_hash, identity_validation_score, identity_status, can_transact
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                user_data['name'],
                user_data['email'],
                user_data['phone'],
                user_data['pan'],
                user_data['device_id'],
                user_data['ip_address'],
                user_data['identity_hash'],
                user_data['identity_validation_score'],
                user_data['identity_status'],
                user_data['can_transact']
            ))
            
            conn.commit()
            conn.close()
            return user_id
        except sqlite3.IntegrityError as e:
            conn.close()
            raise Exception(f"User creation failed: {str(e)}")
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user by user_id."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        
        conn.close()
        return dict(row) if row else None
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Check if email already exists."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        row = cursor.fetchone()
        
        conn.close()
        return dict(row) if row else None
    
    def get_user_by_phone(self, phone: str) -> Optional[Dict]:
        """Check if phone already exists."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE phone = ?', (phone,))
        row = cursor.fetchone()
        
        conn.close()
        return dict(row) if row else None
    
    def get_user_by_pan(self, pan: str) -> Optional[Dict]:
        """Check if PAN already exists."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE pan = ?', (pan,))
        row = cursor.fetchone()
        
        conn.close()
        return dict(row) if row else None
    
    def update_user_status(self, user_id: str, status: str, can_transact: bool = None):
        """Update user verification status."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if can_transact is not None:
            cursor.execute('''
                UPDATE users 
                SET identity_status = ?, can_transact = ?, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (status, can_transact, user_id))
        else:
            cursor.execute('''
                UPDATE users 
                SET identity_status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (status, user_id))
        
        conn.commit()
        conn.close()
    
    def get_all_users(self) -> List[Dict]:
        """Get all users."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users ORDER BY created_at DESC')
        rows = cursor.fetchall()
        
        conn.close()
        return [dict(row) for row in rows]
    
    def get_users_count(self) -> int:
        """Get total number of users."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM users')
        result = cursor.fetchone()
        
        conn.close()
        return result['count'] if result else 0
    
    # ==================== TRANSACTION MANAGEMENT METHODS ====================
    
    def add_transaction(self, transaction_data: Dict) -> str:
        """Save transaction with fraud detection results and return transaction_id."""
        import random
        import string
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Generate unique transaction_id
        while True:
            transaction_id = 'TXN_' + ''.join(random.choices(string.digits, k=10))
            cursor.execute('SELECT 1 FROM transactions WHERE transaction_id = ?', (transaction_id,))
            if not cursor.fetchone():
                break
        
        try:
            cursor.execute('''
                INSERT INTO transactions (
                    transaction_id, user_id, transaction_type, amount, 
                    oldbalanceOrg, newbalanceOrig, recipient_id,
                    fraud_score, risk_level, status,
                    ml_fraud_probability, identity_behavior_score,
                    network_propagation_score, identity_validation_score,
                    explanations
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                transaction_id,
                transaction_data['user_id'],
                transaction_data['transaction_type'],
                transaction_data['amount'],
                transaction_data['oldbalanceOrg'],
                transaction_data['newbalanceOrig'],
                transaction_data.get('recipient_id', ''),
                transaction_data['fraud_score'],
                transaction_data['risk_level'],
                transaction_data['status'],
                transaction_data['ml_fraud_probability'],
                transaction_data['identity_behavior_score'],
                transaction_data['network_propagation_score'],
                transaction_data['identity_validation_score'],
                json.dumps(transaction_data.get('explanations', {}))
            ))
            
            conn.commit()
            conn.close()
            return transaction_id
        except Exception as e:
            conn.close()
            raise Exception(f"Transaction creation failed: {str(e)}")
    
    def get_transaction_by_id(self, transaction_id: str) -> Optional[Dict]:
        """Get transaction details."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM transactions WHERE transaction_id = ?', (transaction_id,))
        row = cursor.fetchone()
        
        conn.close()
        if row:
            result = dict(row)
            if result.get('explanations'):
                result['explanations'] = json.loads(result['explanations'])
            return result
        return None
    
    def get_user_transactions(self, user_id: str, limit: int = 100) -> List[Dict]:
        """Get all transactions for a user."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC LIMIT ?',
            (user_id, limit)
        )
        rows = cursor.fetchall()
        
        conn.close()
        results = []
        for row in rows:
            result = dict(row)
            if result.get('explanations'):
                result['explanations'] = json.loads(result['explanations'])
            results.append(result)
        return results
    
    def get_all_transactions(self, limit: int = 100) -> List[Dict]:
        """Get all transactions."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM transactions ORDER BY created_at DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        
        conn.close()
        results = []
        for row in rows:
            result = dict(row)
            if result.get('explanations'):
                result['explanations'] = json.loads(result['explanations'])
            results.append(result)
        return results
    
    def get_transactions_count(self) -> int:
        """Get total number of transactions."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM transactions')
        result = cursor.fetchone()
        
        conn.close()
        return result['count'] if result else 0
    
    def get_transaction_stats(self) -> Dict:
        """Get transaction statistics."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as total FROM transactions')
        total = cursor.fetchone()['total']
        
        cursor.execute('SELECT COUNT(*) as count FROM transactions WHERE status = ?', ('approved',))
        approved = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM transactions WHERE status = ?', ('rejected',))
        rejected = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM transactions WHERE status = ?', ('review',))
        review = cursor.fetchone()['count']
        
        conn.close()
        
        approval_rate = (approved / total * 100) if total > 0 else 0.0
        
        return {
            'total': total,
            'approved': approved,
            'rejected': rejected,
            'review': review,
            'approval_rate': round(approval_rate, 2)
        }
