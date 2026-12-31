"""Custom password complexity validators for RecycLens AI local accounts."""

from __future__ import annotations

import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


class RecycLensPasswordComplexityValidator:
    """Require uppercase, lowercase, numeric, and special characters."""

    def __init__(self, min_length: int = 8) -> None:
        self.min_length = min_length

    def validate(self, password: str, user=None) -> None:
        errors: list[str] = []
        if len(password) < self.min_length:
            errors.append(f"at least {self.min_length} characters")
        if not re.search(r"[A-Z]", password):
            errors.append("one uppercase letter")
        if not re.search(r"[a-z]", password):
            errors.append("one lowercase letter")
        if not re.search(r"[0-9]", password):
            errors.append("one numeric digit")
        if not re.search(r"[^A-Za-z0-9]", password):
            errors.append("one special symbol")
        if errors:
            raise ValidationError(
                _("Password must contain: %(reqs)s.") % {"reqs": ", ".join(errors)},
                code="password_complexity_failed",
            )

    def get_help_text(self) -> str:
        return _(
            "Your password must be at least %(min_length)d characters and include uppercase, "
            "lowercase, a digit, and a special character."
        ) % {"min_length": self.min_length}
