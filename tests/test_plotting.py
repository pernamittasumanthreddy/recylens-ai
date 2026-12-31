"""Tests for headless Matplotlib model evaluation chart generation."""

from ml_engine.utils.plotting import save_confusion_matrix_plot, save_training_curves_plot


def test_generates_confusion_and_training_pngs(tmp_path):
    cm_file = save_confusion_matrix_plot([[5, 1], [0, 6]], ["plastic", "metals"], tmp_path / "cm.png")
    assert cm_file.exists() and cm_file.stat().st_size > 1000

    curve_file = save_training_curves_plot(
        {"train_loss": [1.2, 0.8, 0.5], "val_loss": [1.3, 0.9, 0.6], "train_accuracy": [0.4, 0.7, 0.85], "val_accuracy": [0.35, 0.65, 0.8]},
        tmp_path / "curves.png",
    )
    assert curve_file.exists() and curve_file.stat().st_size > 1000
