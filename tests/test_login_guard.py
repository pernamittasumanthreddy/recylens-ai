"""Unit tests for LoginGuard brute-force protection."""

from datetime import datetime, timedelta, timezone

from apps.accounts.security import LoginGuard


def test_lockout_triggers_after_threshold_and_expires():
    guard = LoginGuard(max_failures=3, lockout_minutes=10)
    t0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    guard.record_failure("User@Local.test", now=t0)
    guard.record_failure("user@local.test", now=t0)
    assert guard.is_locked("user@local.test", now=t0)[0] is False
    guard.record_failure("user@local.test", now=t0)
    locked, secs = guard.is_locked("user@local.test", now=t0)
    assert locked is True
    assert secs == 600
    assert guard.is_locked("user@local.test", now=t0 + timedelta(minutes=11))[0] is False


def test_reset_clears_lockout():
    guard = LoginGuard(max_failures=2, lockout_minutes=5)
    guard.record_failure("ops@local.test")
    guard.record_failure("ops@local.test")
    assert guard.is_locked("ops@local.test")[0] is True
    guard.reset("ops@local.test")
    assert guard.is_locked("ops@local.test")[0] is False
