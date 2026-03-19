from security.hashing import generate_hash

def create_identity_hash(name, pan, phone):
    identity_string = name + pan + phone
    return generate_hash(identity_string)