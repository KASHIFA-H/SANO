"""
SANO Datetime Utilities
Reusable datetime helpers used across all modules.
"""

from datetime import datetime, timezone


def utcnow() -> datetime:
    """Returns current UTC time (timezone-aware)."""
    return datetime.now(timezone.utc)


def to_utc(dt: datetime) -> datetime:
    """Converts a naive datetime to UTC-aware."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def format_iso(dt: datetime) -> str:
    """Returns ISO 8601 string representation."""
    return dt.isoformat()
