"""Brute-force protection helper for local authentication endpoints."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class AttemptRecord:
    failures: int = 0
    locked_until: datetime | None = None


class LoginGuard:
    """Track consecutive failed login attempts per normalized email address."""

    def __init__(self, max_failures: int = 5, lockout_minutes: int = 15) -> None:
        self.max_failures = max_failures
        self.lockout_minutes = lockout_minutes
        self._records: dict[str, AttemptRecord] = {}

    def _key(self, email: str) -> str:
        return email.strip().lower()

    def is_locked(self, email: str, now: datetime | None = None) -> tuple[bool, int]:
        rec = self._records.get(self._key(email))
        if not rec or not rec.locked_until:
            return False, 0
        current = now or datetime.now(timezone.utc)
        if current >= rec.locked_until:
            self._records.pop(self._key(email), None)
            return False, 0
        remaining = int((rec.locked_until - current).total_seconds())
        return True, max(1, remaining)

    def record_failure(self, email: str, now: datetime | None = None) -> AttemptRecord:
        current = now or datetime.now(timezone.utc)
        key = self._key(email)
        rec = self._records.setdefault(key, AttemptRecord())
        rec.failures += 1
        if rec.failures >= self.max_failures:
            rec.locked_until = current + timedelta(minutes=self.lockout_minutes)
        return rec

    def reset(self, email: str) -> None:
        self._records.pop(self._key(email), None)


default_login_guard = LoginGuard()
