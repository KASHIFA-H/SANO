"""
SANO UUID Utilities
Helpers for UUID generation and validation used across all modules.
"""

import uuid


def generate_uuid() -> uuid.UUID:
    """Generates a new UUID v4."""
    return uuid.uuid4()


def is_valid_uuid(value: str) -> bool:
    """Validates whether a string is a valid UUID."""
    try:
        uuid.UUID(str(value))
        return True
    except ValueError:
        return False


def str_to_uuid(value: str) -> uuid.UUID:
    """Converts string to UUID, raises ValueError if invalid."""
    return uuid.UUID(value)
