"""Tests for stratified dataset manifest splitting and duplicate detection."""

from PIL import Image

from ml_engine.classification.dataset_splitter import build_stratified_split_manifest


def test_detects_duplicates_and_splits_without_leakage(tmp_path):
    for cls in ("plastic", "metals"):
        d = tmp_path / cls
        d.mkdir()
        for i in range(10):
            color = (i * 20, 80, 120) if cls == "plastic" else (180, i * 18, 60)
            Image.new("RGB", (32, 32), color).save(d / f"img_{i}.png")
    # Add exact duplicate inside plastic
    (tmp_path / "plastic" / "dup.png").write_bytes((tmp_path / "plastic" / "img_0.png").read_bytes())

    manifest = build_stratified_split_manifest(tmp_path, 0.7, 0.15, 0.15, seed=7)
    assert manifest["unique_images"] == 20
    assert manifest["duplicate_count"] == 1
    all_paths = [
        item["path"]
        for split in manifest["splits"].values()
        for item in split
    ]
    assert len(all_paths) == len(set(all_paths))
