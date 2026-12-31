"""Reference code parsing and validation utilities."""

from __future__ import annotations

import re

REFERENCE_PATTERNS = {
    "assessment": re.compile(r"^RCL-\d{8}-[A-F0-9]{6}$"),
    "batch": re.compile(r"^BCH-\d{8}-[A-F0-9]{4}$"),
    "transaction": re.compile(r"^TX-\d{8}-[A-F0-9]{4}$"),
}


def identify_reference_type(code: str) -> str | None:
    norm = (code or "").strip().upper()
    for kind, pattern in REFERENCE_PATTERNS.items():
        if pattern.match(norm):
            return kind
    return None
