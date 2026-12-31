"""Illustrative circular-economy CO2e and energy-savings estimators."""

from __future__ import annotations

CO2E_KG_PER_KG_RECYCLED: dict[str, float] = {
    "plastic": 1.80,
    "metals": 6.40,
    "paper": 1.10,
    "glass": 0.45,
    "electronic_waste": 12.50,
    "other_recyclables": 1.30,
}

ENERGY_KWH_PER_KG_SAVED: dict[str, float] = {
    "plastic": 5.8,
    "metals": 14.0,
    "paper": 3.9,
    "glass": 0.7,
    "electronic_waste": 18.5,
    "other_recyclables": 2.1,
}


def estimate_environmental_impact(category_code: str, recoverable_weight_kg: float) -> dict:
    wt = max(0.0, float(recoverable_weight_kg))
    co2_factor = CO2E_KG_PER_KG_RECYCLED.get(category_code, 1.0)
    energy_factor = ENERGY_KWH_PER_KG_SAVED.get(category_code, 2.0)
    return {
        "category": category_code,
        "recoverable_weight_kg": round(wt, 2),
        "estimated_co2e_saved_kg": round(wt * co2_factor, 2),
        "estimated_energy_saved_kwh": round(wt * energy_factor, 2),
        "landfill_diverted_kg": round(wt, 2),
        "is_illustrative_estimate": True,
    }
