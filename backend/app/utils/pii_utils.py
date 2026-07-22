"""
SANO PII Utilities
Reusable PII masking helpers.
Used by the ingestion pipeline, reasoning engine, and audit logger.

Full implementation will go in the PII Protection module.
This utility exposes lightweight helpers for other modules to use
without directly depending on the full PII module.
"""


def mask_email(email: str) -> str:
    """Masks the local part of an email. e.g. john@example.com → j***@example.com"""
    if "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    return f"{local[0]}***@{domain}" if local else f"***@{domain}"


def mask_phone(phone: str) -> str:
    """Masks all but the last 4 digits of a phone number."""
    digits = "".join(filter(str.isdigit, phone))
    return f"****{digits[-4:]}" if len(digits) >= 4 else "****"


def mask_name(name: str) -> str:
    """Returns initials only. e.g. John Doe → J.D."""
    parts = name.strip().split()
    return ".".join(p[0].upper() for p in parts if p) + "." if parts else "***"
