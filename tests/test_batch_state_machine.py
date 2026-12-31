"""Tests for MaterialBatch lifecycle state machine."""

import pytest

from apps.inventory.state_machine import assert_valid_transition, can_transition


def test_valid_and_invalid_batch_transitions():
    assert can_transition("intake", "sorting") is True
    assert can_transition("graded", "baled") is True
    assert can_transition("sold", "intake") is False
    with pytest.raises(ValueError):
        assert_valid_transition("sold", "sorting")
