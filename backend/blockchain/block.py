import json
import time
from security.hashing import generate_hash

class Block:
    def __init__(self, index, identity_hash, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.identity_hash = identity_hash
        self.previous_hash = previous_hash
        self.current_hash = self.compute_hash()

    def compute_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "identity_hash": self.identity_hash,
            "previous_hash": self.previous_hash
        }, sort_keys=True)

        return generate_hash(block_string)