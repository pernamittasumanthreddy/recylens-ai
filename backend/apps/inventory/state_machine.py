"""Lifecycle state machine for MaterialBatch status transitions."""

from __future__ import annotations

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "intake": {"sorting", "graded"},
    "sorting": {"graded"},
    "graded": {"baled", "dispatched"},
    "baled": {"dispatched", "sold"},
    "dispatched": {"sold"},
    "sold": set(),
}


def can_transition(current: str, target: str) -> bool:
    if current == target:
        return True
    return target in ALLOWED_TRANSITIONS.get(current, set())


def assert_valid_transition(current: str, target: str) -> None:
    if not can_transition(current, target):
        raise ValueError(f"Invalid batch status transition: {current} -> {target}")
