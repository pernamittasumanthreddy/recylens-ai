"""Train local RecycLens AI classification (CNN Hybrid) & regression models."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml_engine.classification.train import train_hybrid_cnn_classifier
from ml_engine.regression.train import train_and_compare_regressors
from ml_engine.utils.config import DATASETS_DIR
from ml_engine.utils.sample_data_generator import generate_development_image_dataset


def main() -> None:
    sample_dir = DATASETS_DIR / "sample_images"
    if not sample_dir.exists() or not any(sample_dir.iterdir()):
        print("[1/3] Generating labelled synthetic development images for CNN pipeline verification...")
        info = generate_development_image_dataset(sample_dir, images_per_class=28, size=128, seed=42)
        print(f"      Generated {info['total_images']} development images across {len(info['counts'])} categories.")
    else:
        print(f"[1/3] Using existing local dataset directory: {sample_dir}")

    print("[2/3] Training NumPy CNN + OpenCV Descriptor Hybrid Material Classifier...")
    cls_res = train_hybrid_cnn_classifier(
        dataset_dir=sample_dir,
        epochs=14,
        augment_copies=1,
        is_development_data=True,
        dataset_source="ml_engine/datasets/sample_images (synthetic development data)",
    )
    cm = cls_res["metrics"]
    print(
        f"      Saved {cls_res['version']} | Blend Acc={cm['accuracy']:.4f} | "
        f"F1={cm['f1_macro']:.4f} | CNN-only Acc={cm['cnn_only_accuracy']:.4f}"
    )

    print("[3/3] Training & comparing all regression models (Linear, DT, RF, GB, XGBoost)...")
    reg_res = train_and_compare_regressors(cv_folds=5, seed=42)
    rm = reg_res["metrics"]
    print(f"      Best model: {rm['selected_name']} ({reg_res['version']})")
    for row in rm["comparison"]:
        print(
            f"        - {row['name']:<28} R2={row['r2_score']:.4f}  "
            f"CV_R2={row['cv_r2_mean']:.4f}  MAE=${row['mae']:.2f}  RMSE=${row['rmse']:.2f}"
        )
    print("\nAll local RecycLens AI models trained and registered successfully.")


if __name__ == "__main__":
    main()
