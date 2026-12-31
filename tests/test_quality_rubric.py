"""Tests verifying quality rubric weights always sum to 1.0."""

import pytest

from ml_engine.quality.rubric import CATEGORY_WEIGHTS, GRADE_DESCRIPTIONS, get_weights_for_category


@pytest.mark.parametrize("cat", list(CATEGORY_WEIGHTS.keys()))
def test_weights_sum_to_one(cat):
    w = get_weights_for_category(cat)
    assert sum(w.values()) == pytest.approx(1.0, abs=1e-6)


def test_all_five_grades_documented():
    assert set(GRADE_DESCRIPTIONS.keys()) == {"premium", "good", "average", "low", "rejected"}
