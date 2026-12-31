"""Rich recycling material taxonomy profiles for inspection guidance."""

from __future__ import annotations

from ml_engine.utils.config import MATERIAL_CATEGORIES, MATERIAL_SUBTYPES

CATEGORY_PROFILES: dict[str, dict] = {
    "plastic": {
        "display_name": "Plastic & Polymers",
        "sorting_method": "Resin identification code (#1-#7) & optical NIR verification",
        "common_contaminants": ["food residue", "adhesives", "caps/rings", "multi-layer foil"],
        "visual_confidence_note": "Clear PET vs PVC cannot always be distinguished by RGB alone; verify resin stamp.",
        "density_note": "PET ~1.38 g/cm³, HDPE ~0.95 g/cm³ (float/sink test helpful)",
        "primary_value_drivers": ["single-resin purity", "clear vs colored", "washed flake readiness"],
    },
    "metals": {
        "display_name": "Metals & Alloys",
        "sorting_method": "Magnetic ferrous check & eddy-current non-ferrous separation",
        "common_contaminants": ["paint/coatings", "insulation sheathing", "attached rubber", "oil"],
        "visual_confidence_note": "Stainless steel vs aluminium may appear similar under bright glare; verify via magnet & weight.",
        "density_note": "Aluminium ~2.7 g/cm³, Copper ~8.96 g/cm³, Steel ~7.85 g/cm³",
        "primary_value_drivers": ["alloy purity", "bare bright vs coated copper", "bale density"],
    },
    "paper": {
        "display_name": "Paper & Cardboard",
        "sorting_method": "Fiber grade sorting & dry bale compaction",
        "common_contaminants": ["moisture/mold", "grease/wax", "plastic windows", "staples/tape"],
        "visual_confidence_note": "Moisture severity is better measured with a pinless meter than photography.",
        "density_note": "Corrugated OCC typically baled to 450-550 kg/m³",
        "primary_value_drivers": ["low moisture (<12%)", "long kraft fiber", "unprinted brightness"],
    },
    "glass": {
        "display_name": "Glass Cullet",
        "sorting_method": "Color sorting (flint/clear, green, amber) & CSP removal",
        "common_contaminants": ["ceramics/stones/porcelain", "metal caps", "heat-resistant Pyrex"],
        "visual_confidence_note": "Small CSP fragments sharply reduce furnace batch quality.",
        "density_note": "Soda-lime glass ~2.5 g/cm³",
        "primary_value_drivers": ["strict color separation", "low non-glass debris", "dry cullet"],
    },
    "electronic_waste": {
        "display_name": "Electronic Waste (E-Waste)",
        "sorting_method": "Manual dismantling, ESD containment & PCB grade sorting",
        "common_contaminants": ["damaged Li-ion cells", "toner dust", "non-metallic housings"],
        "visual_confidence_note": "Gold/copper concentration depends on board class and cannot be quantified from photo.",
        "density_note": "Varies widely by assembly; remove batteries before shredding",
        "primary_value_drivers": ["intact reusability", "PCB grade tier", "copper harness recovery"],
    },
    "other_recyclables": {
        "display_name": "Other Recyclables",
        "sorting_method": "Dedicated chemistry/fiber segregation",
        "common_contaminants": ["mixed synthetic blends", "oil saturation", "chemical leakage"],
        "visual_confidence_note": "Battery chemistry labels must always be inspected physically.",
        "density_note": "Depends on stream (textiles, vulcanized rubber, batteries, organics)",
        "primary_value_drivers": ["stream homogeneity", "safe containment", "moisture control"],
    },
}


def get_category_profile(category_code: str) -> dict:
    return CATEGORY_PROFILES.get(category_code, {})


def verify_taxonomy_completeness() -> dict[str, int]:
    return {
        "categories": len(MATERIAL_CATEGORIES),
        "profiles": len(CATEGORY_PROFILES),
        "subtypes": sum(len(v) for v in MATERIAL_SUBTYPES.values()),
    }
