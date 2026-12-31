"""Tests for local ML registry hashing and atomic JSON utilities."""

from ml_engine.utils.registry import read_json, sha256_bytes, sha256_file, write_json


def test_hashing_and_atomic_json(tmp_path):
    data = b"recyclens-local-payload"
    f = tmp_path / "sample.bin"
    f.write_bytes(data)
    assert sha256_file(f) == sha256_bytes(data)

    jp = tmp_path / "meta.json"
    write_json(jp, {"version": "cls-test", "accuracy": 0.95})
    assert read_json(jp)["version"] == "cls-test"
    assert read_json(tmp_path / "missing.json", default={"empty": True}) == {"empty": True}
