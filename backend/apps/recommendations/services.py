"""Intelligent rule-based recovery recommendation engine."""

from __future__ import annotations

from typing import Any


DOWNSTREAM_MAP = {
    "plastic": ["rPET/rHDPE pelletizing", "Food-grade bottle-to-bottle (clean PET)", "Composite lumber & textile fibers"],
    "metals": ["Secondary smelting & billet casting", "Coil/extrusion feedstock", "Industrial alloy recovery"],
    "paper": ["Repulping & corrugated medium production", "Molded fiber packaging", "Recycled office stock"],
    "glass": ["Furnace cullet remelting", "Architectural terrazzo aggregate", "Bottle-to-bottle glass production"],
    "electronic_waste": ["Precious metal hydrometallurgy", "Copper wire granulation", "Verified component harvesting"],
    "other_recyclables": ["Mechanical fiber/rubber shredding", "Controlled battery cell recycling", "Composting (organic only)"],
}


def generate_recovery_recommendation(
    *,
    category: str,
    subtype: str,
    quality_score: float,
    quality_grade: str,
    contamination_pct: float,
    recoverable_pct: float,
    mixed_materials: bool = False,
    reusable_condition: bool = False,
    moisture_level: float = 0.0,
) -> dict[str, Any]:
    """Generate actionable, explainable material recovery advice."""
    tips: list[str] = []
    safety = ""
    priority = "normal"

    # Hazardous / battery / PCB safety overrides
    if subtype == "batteries":
        method = "safe_handling"
        label = "Safe Handling & Specialized Battery Recovery"
        priority = "caution"
        reason = (
            "Batteries contain reactive electrolytes and heavy metals requiring thermal-safe storage "
            "and certified downstream cell recovery rather than standard shredding."
        )
        safety = "Store in insulated, dry containers. Tape exposed terminals to prevent short-circuit fire hazards."
        tips = ["Segregate by chemistry (Li-ion, NiMH, lead-acid) before dispatch.", "Prevent crushing or puncture."]
        rule_code = "hazard_battery_v1"
    elif quality_grade == "rejected" or contamination_pct >= 70.0 or quality_score < 25.0:
        method = "rejection"
        label = "Reject / Unsuitable for Recovery"
        priority = "caution"
        reason = (
            f"Quality score ({quality_score:.1f}/100) and contamination level ({contamination_pct:.1f}%) "
            "fall below economically and technically viable recovery thresholds."
        )
        tips = [
            "Evaluate whether isolated dry/clean fractions can be manually salvaged before disposal.",
            "Investigate upstream source separation to prevent whole-lot contamination.",
        ]
        rule_code = "reject_low_quality_v1"
    elif category == "electronic_waste":
        if reusable_condition and quality_score >= 72.0:
            method = "refurbishment"
            label = "Refurbishment & Component Reuse"
            priority = "high"
            reason = (
                "High-condition electronic items deliver substantially higher recovery value through "
                "testing, refurbishment, and functional reuse than destructive smelting."
            )
            tips = ["Perform ESD-safe functional diagnostics.", "Sanitize any persistent data storage prior to resale."]
            rule_code = "ewaste_refurb_v1"
        else:
            method = "specialized_recycling"
            label = "Specialized E-Waste Recycling"
            priority = "high"
            reason = (
                f"{subtype.replace('_', ' ').title()} contains recoverable copper, gold traces, and alloys "
                "best processed through licensed PCB/e-waste refining lines."
            )
            safety = "Avoid open burning or manual acid leaching. Follow ESD and particulate protection protocols."
            tips = ["Remove intact batteries prior to mechanical disassembly.", "Sort high-grade PCBs separately from low-grade boards."]
            rule_code = "ewaste_specialized_v1"
    elif reusable_condition and quality_score >= 82.0 and contamination_pct < 12.0:
        method = "reuse"
        label = "Direct Reuse"
        priority = "high"
        reason = (
            f"Material achieved {quality_grade.title()} grade ({quality_score:.1f}/100) with minimal "
            "visible wear or contamination, making direct reuse the highest-value circular pathway."
        )
        tips = ["Inspect structural integrity and clean lightly before redistribution."]
        rule_code = "direct_reuse_v1"
    elif mixed_materials:
        method = "material_separation"
        label = "Material Separation & Sorting"
        priority = "high"
        reason = (
            "Mixed material stream detected. Separating into single-polymer, mono-alloy, or color-sorted "
            "fractions unlocks higher buyer rates and lowers downstream rejection."
        )
        tips = [
            "Separate incompatible resin types/alloys prior to baling.",
            "Remove non-recyclable attachments, caps, foams, or foil liners.",
        ]
        rule_code = "mixed_separation_v1"
    elif category == "paper" and moisture_level >= 35.0:
        method = "cleaning_and_sorting"
        label = "Drying, Sorting & Moisture Mitigation"
        priority = "caution"
        reason = (
            f"Elevated moisture indicator ({moisture_level:.1f}%) risks fiber weakening and mold growth "
            "in paper/cardboard bales."
        )
        tips = [
            "Dry stock under ventilated shelter before compaction.",
            "Isolate wet or grease-soaked sheets from clean corrugated kraft.",
        ]
        rule_code = "paper_moisture_v1"
    elif contamination_pct >= 22.0 or quality_grade == "average":
        method = "cleaning_and_sorting"
        label = "Cleaning & Pre-Sorting"
        reason = (
            f"Moderate contamination ({contamination_pct:.1f}%) or Average grade ({quality_score:.1f}/100) "
            "can be upgraded by targeted washing, de-dusting, and manual sorting before recycling."
        )
        tips = [
            "Rinse food/oil residue where water recovery is available.",
            "Remove labels, adhesives, or foreign fragments to elevate grade toward Good/Premium.",
        ]
        rule_code = "clean_sort_upgrade_v1"
    else:
        method = "direct_recycling"
        label = "Direct Recycling"
        priority = "high"
        reason = (
            f"Clean, single-stream {subtype.replace('_', ' ').title()} scoring {quality_score:.1f}/100 "
            f"({quality_grade.title()}) is ready for direct baling and primary recycling intake."
        )
        tips = ["Maintain dry, segregated storage to preserve grade rating prior to shipment."]
        rule_code = "direct_recycling_v1"

    loss_pct = round(max(0.0, 100.0 - recoverable_pct), 2)
    return {
        "method": method,
        "method_label": label,
        "priority": priority,
        "reason": reason,
        "estimated_recoverable_pct": round(recoverable_pct, 2),
        "estimated_material_loss_pct": loss_pct,
        "quality_improvement_tips": tips,
        "safety_notes": safety,
        "downstream_applications": DOWNSTREAM_MAP.get(category, ["Material recovery facility sorting"]),
        "rule_code": rule_code,
    }
