"""Tests verifying recycling taxonomy completeness."""

from ml_engine.classification.taxonomy import get_category_profile, verify_taxonomy_completeness
from ml_engine.utils.config import MATERIAL_CATEGORIES


def test_every_category_has_profile():
    stats = verify_taxonomy_completeness()
    assert stats["categories"] == stats["profiles"] == 6
    assert stats["subtypes"] >= 28
    for code in MATERIAL_CATEGORIES:
        profile = get_category_profile(code)
        assert profile["sorting_method"]
        assert profile["common_contaminants"]
