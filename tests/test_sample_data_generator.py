"""Tests confirming synthetic datasets are bounded and explicitly labelled."""

from ml_engine.utils.sample_data_generator import (
    generate_development_image_dataset,
    generate_synthetic_valuation_dataset,
)


def test_development_dataset_generators(tmp_path):
    img_info = generate_development_image_dataset(tmp_path / "imgs", images_per_class=2, size=64, seed=11)
    assert img_info["is_development_data"] is True
    assert img_info["total_images"] == 12

    df = generate_synthetic_valuation_dataset(tmp_path / "val.csv", n_samples=120, seed=11)
    assert len(df) == 120
    assert df["is_synthetic"].all()
    assert (df["net_recovery_value"] >= 0).all()
