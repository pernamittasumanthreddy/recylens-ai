"""Electronic waste visual cue analyzer with mandatory ESD/battery safety notices."""

from __future__ import annotations

from ml_engine.classification.preprocessing import PreprocessedImage


def analyze_ewaste_stream(prep: PreprocessedImage) -> dict:
    hsv = prep.hsv
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    pcb_green = float(((h >= 40) & (h <= 85) & (s > 50) & (v < 165)).mean())
    gold_copper = float(((h >= 10) & (h <= 30) & (s > 80) & (v > 90)).mean())
    if pcb_green > 0.25:
        hint = "circuit_board"
    elif gold_copper > 0.18:
        hint = "cables"
    else:
        hint = "electronic_components"
    return {
        "category": "electronic_waste",
        "advisory_subtype": hint,
        "pcb_solder_mask_ratio": round(pcb_green, 4),
        "copper_gold_trace_ratio": round(gold_copper, 4),
        "safety_warning": "Remove intact lithium batteries before dismantling; follow ESD containment.",
    }
