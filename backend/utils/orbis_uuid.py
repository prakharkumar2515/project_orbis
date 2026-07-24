import time
import secrets
import uuid

def generate_uuidv7() -> uuid.UUID:
    """
    Generate a UUIDv7 (time-based, random variant) according to RFC 9562 / RFC 4122 update.
    UUIDv7 Layout:
    - 48 bits: Unix timestamp in milliseconds
    - 4 bits: Version (value 7, binary 0111)
    - 12 bits: Random/sequence bits (rand_a)
    - 2 bits: Variant (value 2, binary 10)
    - 62 bits: Random bits (rand_b)
    """
    # 48-bit timestamp (milliseconds since Unix epoch)
    unix_ts_ms = int(time.time() * 1000) & 0xFFFFFFFFFFFF
    
    # 12-bit rand_a
    rand_a = secrets.randbits(12)
    
    # 62-bit rand_b
    rand_b = secrets.randbits(62)
    
    # Construct the 128-bit integer:
    # unix_ts_ms (48 bits) -> shift by 80
    # version 7 (4 bits) -> shift by 76
    # rand_a (12 bits) -> shift by 64
    # variant 2 (2 bits) -> shift by 62
    # rand_b (62 bits) -> shift by 0
    uuid_int = (unix_ts_ms << 80) | (7 << 76) | (rand_a << 64) | (2 << 62) | rand_b
    
    return uuid.UUID(int=uuid_int)

def generate_uuidv7_str() -> str:
    """
    Generate a UUIDv7 and return its standard string representation.
    """
    return str(generate_uuidv7())

async def generate_prefixed_uuid(entity_type: str, get_prefix_fn, uuid_fn=generate_uuidv7_str) -> str:
    """
    Helper function that takes functions as input arguments:
    Given object type, get_prefix_fn, and uuid_fn, returns a prefix_uuid as a string.
    """
    prefix = await get_prefix_fn(entity_type)
    uuid_str = uuid_fn()
    return f"{prefix}_{uuid_str}"
