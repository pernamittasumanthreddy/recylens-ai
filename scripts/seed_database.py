"""Seed RecycLens AI database with realistic domain data, all RBAC roles, and real ML runs."""

from __future__ import annotations

import os
import random
import shutil
import sys
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"
for p in (str(ROOT), str(BACKEND)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

import django

django.setup()

from django.conf import settings
from django.core.files import File
from django.utils import timezone

from apps.accounts.models import Role, User
from apps.audit.models import AuditLog, SystemConfiguration
from apps.classification.models import MLModel, ModelEvaluation, TrainingDataset
from apps.core.permissions import (
    ROLE_CENTER_MANAGER,
    ROLE_CUSTOMER,
    ROLE_INSPECTOR,
    ROLE_SCRAP_DEALER,
    ROLE_SUPER_ADMIN,
)
from apps.inventory.models import InventoryItem, MaterialBatch
from apps.materials.models import (
    MaterialCategory,
    MaterialImage,
    MaterialRate,
    MaterialRateHistory,
    MaterialSubtype,
)
from apps.notifications.models import Notification
from apps.organizations.models import Organization, RecyclingCenter, ScrapDealer
from apps.quality.models import MaterialQuality
from apps.recommendations.models import RecoveryRecommendation
from apps.recommendations.services import generate_recovery_recommendation
from apps.transactions.models import PurchaseRecord, SalesRecord, Transaction
from apps.valuation.models import MaterialAssessment, MaterialQuantity, ValuationPrediction
from ml_engine.quality.quality_assessment import UserQualityInputs, assess_material_quality
from ml_engine.regression.predict import predict_recovery_value
from ml_engine.utils.config import (
    DEFAULT_PROCESSING_COST_PER_KG,
    DEFAULT_REFERENCE_RATES,
    MATERIAL_SUBTYPES,
)
from ml_engine.utils.registry import load_registry, sha256_file

CATEGORY_META = {
    "plastic": ("Plastic", "#2F6F5E", "Bottle", "Rinse containers and sort by resin code (#1 PET–#7)."),
    "metals": ("Metals", "#B8734A", "Cpu", "Segregate ferrous vs non-ferrous alloys using magnet check."),
    "paper": ("Paper & Cardboard", "#8E7351", "FileText", "Store dry and flat; isolate grease/moisture contaminated stock."),
    "glass": ("Glass", "#4E7A74", "Sparkles", "Sort by color (clear, green, amber) and handle broken cullet with PPE."),
    "electronic_waste": ("Electronic Waste", "#1F4B3E", "CircuitBoard", "Use ESD-safe bins; remove batteries prior to disassembly.", True),
    "other_recyclables": ("Other Recyclables", "#5D6659", "Layers", "Segregate textiles, rubber, organics, and batteries separately."),
}


def seed_roles() -> dict[str, Role]:
    specs = [
        (ROLE_SUPER_ADMIN, "Super Administrator", "Full platform governance, rates, ML models, audit logs, and users."),
        (ROLE_CENTER_MANAGER, "Recycling Center Manager", "Operations, batches, staff oversight, and recovery analytics."),
        (ROLE_INSPECTOR, "Material Inspector", "Image intake, CNN classification review, quality grading, and corrections."),
        (ROLE_SCRAP_DEALER, "Scrap Dealer", "Valuations, inventory tracking, purchase and sales transactions."),
        (ROLE_CUSTOMER, "Customer", "Submit recyclable images, review valuations, and download reports."),
    ]
    roles = {}
    for code, name, desc in specs:
        role, _ = Role.objects.update_or_create(
            code=code, defaults={"name": name, "description": desc, "is_system": True}
        )
        roles[code] = role
    return roles


def seed_orgs_and_users(roles: dict[str, Role]) -> tuple[Organization, list[RecyclingCenter], list[ScrapDealer], dict[str, User]]:
    org, _ = Organization.objects.get_or_create(
        name="VerdantLoop Material Labs",
        defaults={
            "org_type": "recycling_company",
            "registration_number": "VL-2026-0412",
            "contact_email": "ops@verdantloop.local",
            "contact_phone": "+1-555-0148",
            "address": "480 Circular Park Drive",
            "city": "Portland",
            "country": "USA",
        },
    )
    org2, _ = Organization.objects.get_or_create(
        name="Meridian Civic Recovery",
        defaults={
            "org_type": "municipality",
            "registration_number": "MCR-9920",
            "contact_email": "intake@meridiancivic.local",
            "city": "Seattle",
            "country": "USA",
        },
    )

    c1, _ = RecyclingCenter.objects.get_or_create(
        facility_code="FAC-PDX-01",
        defaults={
            "organization": org,
            "name": "Northside Optical Sorting Facility",
            "city": "Portland",
            "capacity_tonnes_per_day": Decimal("28.50"),
            "accepted_categories": list(CATEGORY_META.keys()),
            "manager_name": "Maya Lindholm",
            "contact_phone": "+1-555-0192",
        },
    )
    c2, _ = RecyclingCenter.objects.get_or_create(
        facility_code="FAC-PDX-02",
        defaults={
            "organization": org,
            "name": "Riverfront Alloy & E-Waste Hub",
            "city": "Portland",
            "capacity_tonnes_per_day": Decimal("14.00"),
            "accepted_categories": ["metals", "electronic_waste", "plastic"],
            "manager_name": "Devon Patel",
            "contact_phone": "+1-555-0198",
        },
    )

    d1, _ = ScrapDealer.objects.get_or_create(
        business_name="Cascade Non-Ferrous Traders",
        defaults={
            "organization": org2,
            "license_number": "SCR-4410",
            "contact_person": "Rohan Nair",
            "email": "trading@cascademetals.local",
            "phone": "+1-555-0211",
            "city": "Portland",
            "specialized_categories": ["metals", "electronic_waste"],
            "reliability_rating": Decimal("4.80"),
        },
    )
    d2, _ = ScrapDealer.objects.get_or_create(
        business_name="Pacific Fiber & Polymer Co.",
        defaults={
            "organization": org2,
            "license_number": "SCR-4488",
            "contact_person": "Elena Brooks",
            "email": "buyers@pacificfiber.local",
            "phone": "+1-555-0224",
            "city": "Tacoma",
            "specialized_categories": ["plastic", "paper", "glass"],
            "reliability_rating": Decimal("4.55"),
        },
    )

    user_specs = [
        ("admin@recyclens.local", "Arjun Mehta", ROLE_SUPER_ADMIN, "Director of Material Intelligence", True),
        ("manager@recyclens.local", "Maya Lindholm", ROLE_CENTER_MANAGER, "Facility Operations Manager", False),
        ("inspector@recyclens.local", "Lucas Ferreira", ROLE_INSPECTOR, "Senior Quality Inspector", False),
        ("dealer@recyclens.local", "Rohan Nair", ROLE_SCRAP_DEALER, "Non-Ferrous Procurement Lead", False),
        ("customer@recyclens.local", "Hannah Chen", ROLE_CUSTOMER, "Sustainability Coordinator", False),
    ]
    users: dict[str, User] = {}
    for email, name, r_code, title, is_super in user_specs:
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "full_name": name,
                "role": roles[r_code],
                "organization": org,
                "recycling_center": c1,
                "job_title": title,
                "is_staff": is_super,
                "is_superuser": is_super,
                "is_verified": True,
            },
        )
        if created:
            user.set_password("RecycLens@2026")
            user.save()
        users[r_code] = user

    return org, [c1, c2], [d1, d2], users


def seed_materials(admin_user: User) -> tuple[dict[str, MaterialCategory], dict[str, MaterialSubtype]]:
    cats: dict[str, MaterialCategory] = {}
    subs: dict[str, MaterialSubtype] = {}
    co2_map = {
        "plastic": 1.8,
        "metals": 6.4,
        "paper": 1.1,
        "glass": 0.45,
        "electronic_waste": 12.5,
        "other_recyclables": 1.3,
    }
    for idx, (code, meta) in enumerate(CATEGORY_META.items()):
        name, color, icon, guide = meta[0], meta[1], meta[2], meta[3]
        hazardous = meta[4] if len(meta) > 4 else False
        cat, _ = MaterialCategory.objects.update_or_create(
            code=code,
            defaults={
                "name": name,
                "color_hex": color,
                "icon_name": icon,
                "handling_guidelines": guide,
                "is_hazardous": hazardous,
                "default_processing_cost_per_kg": Decimal(str(DEFAULT_PROCESSING_COST_PER_KG[code])),
                "sort_order": idx,
            },
        )
        cats[code] = cat

        for sub_code, sub_name in MATERIAL_SUBTYPES[code]:
            sub, _ = MaterialSubtype.objects.update_or_create(
                code=sub_code,
                defaults={
                    "category": cat,
                    "name": sub_name,
                    "typical_recovery_rate_pct": Decimal("82.00" if code == "metals" else "74.00"),
                    "environmental_co2_saved_per_kg": Decimal(str(co2_map[code])),
                },
            )
            subs[sub_code] = sub

            rate_val = Decimal(str(DEFAULT_REFERENCE_RATES[sub_code]))
            proc_val = Decimal(str(DEFAULT_PROCESSING_COST_PER_KG[code]))
            rate_obj, created = MaterialRate.objects.get_or_create(
                subtype=sub,
                defaults={
                    "rate_per_kg": rate_val,
                    "processing_cost_per_kg": proc_val,
                    "currency": "USD",
                    "source_label": "Administrator Baseline Rate (Local)",
                    "updated_by": admin_user,
                },
            )
            if created:
                MaterialRateHistory.objects.create(
                    subtype=sub,
                    previous_rate_per_kg=None,
                    new_rate_per_kg=rate_val,
                    processing_cost_per_kg=proc_val,
                    currency="USD",
                    reason="Initial baseline local rate seed",
                    changed_by=admin_user,
                )
    return cats, subs


def sync_trained_ml_models(admin_user: User) -> None:
    reg = load_registry()
    for task in ("classification", "regression"):
        active = reg.get(task, {}).get("active_version")
        for m in reg.get(task, {}).get("models", []):
            is_act = m["version"] == active
            obj, created = MLModel.objects.update_or_create(
                version=m["version"],
                defaults={
                    "name": f"RecycLens {task.title()} ({m['version']})",
                    "task": task,
                    "algorithm": m.get("algorithm", ""),
                    "artifact_path": m.get("artifact_path", ""),
                    "status": "active" if is_act else "archived",
                    "is_active": is_act,
                    "is_development_data": bool(m.get("is_development_data", True)),
                    "dataset_source": m.get("dataset_source", ""),
                    "metrics_json": m.get("metrics", {}),
                    "trained_by": admin_user,
                },
            )
            if created:
                if task == "classification":
                    p_name, p_val = "accuracy", float(m.get("metrics", {}).get("accuracy", 0.0))
                    cm = m.get("metrics", {}).get("confusion_matrix", [])
                    sc = int(m.get("metrics", {}).get("held_out_test_count", 0))
                else:
                    p_name, p_val = "r2_score", float(m.get("metrics", {}).get("best_metrics", {}).get("r2_score", 0.0))
                    cm = []
                    sc = int(m.get("metrics", {}).get("test_count", 0))
                ModelEvaluation.objects.create(
                    ml_model=obj,
                    evaluation_name="Initial Held-out Evaluation",
                    sample_count=sc,
                    primary_metric_name=p_name,
                    primary_metric_value=p_val,
                    metrics_json=m.get("metrics", {}),
                    confusion_matrix=cm,
                )

    sample_dir = ROOT / "ml_engine" / "datasets" / "sample_images"
    if sample_dir.exists():
        dist = {d.name: len(list(d.glob("*"))) for d in sample_dir.iterdir() if d.is_dir()}
        TrainingDataset.objects.update_or_create(
            name="Bundled Development Texture Dataset",
            defaults={
                "description": "Synthetic texture images generated locally solely to verify CNN training and evaluation pipelines.",
                "task": "classification",
                "storage_path": str(sample_dir),
                "total_items": sum(dist.values()),
                "duplicate_count": 0,
                "class_distribution": dist,
                "split_config": {"train": 0.7, "validation": 0.1, "test": 0.2},
                "status": "development",
                "is_development_data": True,
                "created_by": admin_user,
            },
        )


def seed_assessments_and_ops(
    org: Organization,
    centers: list[RecyclingCenter],
    dealers: list[ScrapDealer],
    users: dict[str, User],
    cats: dict[str, MaterialCategory],
    subs: dict[str, MaterialSubtype],
) -> None:
    if MaterialAssessment.objects.exists():
        print("Assessments already exist — skipping duplicate operational seed.")
        return

    rng = random.Random(42)
    img_dir = ROOT / "frontend" / "src" / "assets" / "images"
    cat_to_photo = {
        "plastic": img_dir / "material-plastic.jpg",
        "metals": img_dir / "material-metals.jpg",
        "paper": img_dir / "material-paper.jpg",
        "glass": img_dir / "material-glass.jpg",
        "electronic_waste": img_dir / "material-ewaste.jpg",
        "other_recyclables": img_dir / "hero-lab.jpg",
    }

    samples = [
        ("metals", "copper", 145.0, 91.0, 4.0, 0.94, "Coiled Bright Copper Wire Lot"),
        ("electronic_waste", "circuit_board", 48.5, 84.0, 8.0, 0.89, "Server Motherboard PCB Recovery Batch"),
        ("metals", "aluminium", 320.0, 88.0, 5.0, 0.96, "Crushed Beverage Aluminium Cans"),
        ("plastic", "pet", 410.0, 79.0, 11.0, 0.91, "Sorted Clear PET Bottles — Bale 4"),
        ("paper", "cardboard", 680.0, 76.0, 12.0, 0.92, "Corrugated Kraft Cardboard Intake"),
        ("glass", "clear_glass", 520.0, 85.0, 6.0, 0.87, "Clear Flint Glass Cullet"),
        ("metals", "brass", 78.0, 82.0, 9.0, 0.86, "Industrial Brass Valve Fittings"),
        ("plastic", "hdpe", 240.0, 72.0, 15.0, 0.84, "Opaque HDPE Container Stock"),
        ("electronic_waste", "cables", 112.0, 68.0, 18.0, 0.78, "Insulated Copper Power Cables"),
        ("paper", "office_paper", 295.0, 90.0, 3.0, 0.95, "Shredded White Office Paper"),
        ("glass", "green_glass", 380.0, 62.0, 24.0, 0.74, "Mixed Green Beverage Bottles"),
        ("other_recyclables", "batteries", 64.0, 70.0, 10.0, 0.81, "Industrial Sealed Battery Intake"),
        ("plastic", "mixed_plastic", 190.0, 43.0, 38.0, 0.56, "Post-Consumer Mixed Film Plastics"),
        ("metals", "steel", 850.0, 78.0, 12.0, 0.93, "Structural Steel Offcuts"),
        ("paper", "newspaper", 310.0, 64.0, 22.0, 0.88, "Bundled Newsprint Archive"),
        ("electronic_waste", "computer_parts", 92.0, 86.0, 6.0, 0.90, "Retired Workstation Power Supplies"),
    ]

    reg = load_registry()
    cls_ver = reg.get("classification", {}).get("active_version") or "dev"

    created_assessments = []
    now = timezone.now()
    for idx, (cat_code, sub_code, weight_kg, target_q, contam, conf, title) in enumerate(samples):
        cat = cats[cat_code]
        sub = subs[sub_code]
        owner = users[ROLE_INSPECTOR] if idx % 3 == 0 else (users[ROLE_CUSTOMER] if idx % 3 == 1 else users[ROLE_CENTER_MANAGER])

        photo_path = cat_to_photo.get(cat_code)
        img_obj = None
        if photo_path and photo_path.exists():
            dst_name = f"seed_{cat_code}_{idx}.jpg"
            media_target = Path(settings.MEDIA_ROOT) / "uploads" / dst_name
            media_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(photo_path, media_target)
            img_obj = MaterialImage.objects.create(
                uploaded_by=owner,
                image=f"uploads/{dst_name}",
                original_filename=photo_path.name,
                file_size_bytes=media_target.stat().st_size,
                width=1200,
                height=900,
                mime_type="image/jpeg",
                sha256_hash=sha256_file(media_target),
                preprocessing_meta={"source": "local_studio_seed", "sharpness_laplacian_var": 182.4},
            )

        q_res = assess_material_quality(
            preprocessed=None,
            user_inputs=UserQualityInputs(
                contamination_pct=contam,
                dirt_dust_level=max(2.0, contam * 0.85),
                moisture_level=max(2.0, contam * 0.4),
                damage_level=max(3.0, 100.0 - target_q - contam * 0.3),
                estimated_purity_pct=min(98.0, target_q + 5.0),
                mixed_materials_detected="mixed" in sub_code,
                reusable_condition=sub_code == "computer_parts",
                surface_condition="pristine" if target_q >= 88 else ("good" if target_q >= 70 else "worn"),
                measured_physically=idx % 2 == 0,
            ),
            category=cat_code,
        )
        quality_obj = MaterialQuality.objects.create(
            overall_score=Decimal(str(q_res["overall_score"])),
            quality_grade=q_res["quality_grade"],
            rate_multiplier=Decimal(str(q_res["rate_multiplier"])),
            estimated_recoverable_pct=Decimal(str(q_res["estimated_recoverable_pct"])),
            contamination_pct=Decimal(str(contam)),
            dirt_dust_level=Decimal(str(round(max(2.0, contam * 0.85), 2))),
            moisture_level=Decimal(str(round(max(2.0, contam * 0.4), 2))),
            damage_level=Decimal(str(round(max(3.0, 100.0 - target_q), 2))),
            estimated_purity_pct=Decimal(str(round(min(98.0, target_q + 5.0), 2))),
            mixed_materials_detected="mixed" in sub_code,
            reusable_condition=sub_code == "computer_parts",
            surface_condition="pristine" if target_q >= 88 else ("good" if target_q >= 70 else "worn"),
            measured_physically=idx % 2 == 0,
            visual_indicators={"dirt_indicator": round(contam * 0.7, 1), "is_visual_estimate_only": True},
            factor_breakdown=q_res["factor_breakdown"],
            data_provenance_notice=q_res["data_provenance_notice"],
        )

        quantity_obj = MaterialQuantity.objects.create(
            entered_value=Decimal(str(weight_kg)),
            entered_unit="kg",
            gross_weight_kg=Decimal(str(round(weight_kg * 1.02, 4))),
            packaging_weight_kg=Decimal(str(round(weight_kg * 0.02, 4))),
            net_weight_kg=Decimal(str(weight_kg)),
            item_count=rng.randint(8, 120),
            contamination_pct=Decimal(str(contam)),
        )

        rate_obj = MaterialRate.objects.get(subtype=sub)
        val_res = predict_recovery_value(
            category=cat_code,
            subtype=sub_code,
            net_weight_kg=weight_kg,
            quality_score=q_res["overall_score"],
            contamination_pct=contam,
            recoverable_pct=q_res["estimated_recoverable_pct"],
            admin_rate_per_kg=float(rate_obj.rate_per_kg),
            processing_cost_per_kg=float(rate_obj.processing_cost_per_kg),
            rate_multiplier=q_res["rate_multiplier"],
            rate_source=rate_obj.source_label,
        )
        valuation_obj = ValuationPrediction.objects.create(
            prediction_source=val_res["prediction_source"],
            model_version=val_res["model_version"] or "",
            model_algorithm=val_res["model_algorithm"],
            is_development_model=val_res["is_development_model"],
            rate_source=val_res["rate_source"],
            currency="USD",
            base_material_rate_per_kg=Decimal(str(val_res["base_material_rate_per_kg"])),
            quality_multiplier=Decimal(str(val_res["quality_multiplier"])),
            quality_adjusted_rate_per_kg=Decimal(str(val_res["quality_adjusted_rate_per_kg"])),
            processing_cost_per_kg=Decimal(str(val_res["processing_cost_per_kg"])),
            recovery_efficiency=Decimal(str(val_res["recovery_efficiency"])),
            recoverable_pct=Decimal(str(val_res["recoverable_pct"])),
            recoverable_weight_kg=Decimal(str(val_res["recoverable_weight_kg"])),
            material_loss_kg=Decimal(str(val_res["material_loss_kg"])),
            gross_material_value=Decimal(str(val_res["gross_material_value"])),
            processing_cost=Decimal(str(val_res["processing_cost"])),
            formula_net_value=Decimal(str(val_res["formula_net_value"])),
            estimated_net_recovery_value=Decimal(str(val_res["estimated_net_recovery_value"])),
            confidence_range_low=Decimal(str(val_res["confidence_range_low"])),
            confidence_range_high=Decimal(str(val_res["confidence_range_high"])),
            formula_breakdown=val_res["formula_breakdown"],
            disclaimer=val_res["disclaimer"],
        )

        rec_res = generate_recovery_recommendation(
            category=cat_code,
            subtype=sub_code,
            quality_score=q_res["overall_score"],
            quality_grade=q_res["quality_grade"],
            contamination_pct=contam,
            recoverable_pct=q_res["estimated_recoverable_pct"],
            mixed_materials="mixed" in sub_code,
            reusable_condition=sub_code == "computer_parts",
        )
        rec_obj = RecoveryRecommendation.objects.create(**rec_res)

        probs = {k: round((1.0 - conf) / 5.0, 4) for k in CATEGORY_META.keys()}
        probs[cat_code] = round(conf, 4)

        assessment = MaterialAssessment.objects.create(
            user=owner,
            organization=org,
            recycling_center=centers[idx % len(centers)],
            image=img_obj,
            category=cat,
            subtype=sub,
            quality=quality_obj,
            quantity=quantity_obj,
            valuation=valuation_obj,
            recommendation=rec_obj,
            status="completed",
            predicted_category_code=cat_code,
            predicted_subtype_code=sub_code,
            classification_confidence=conf,
            confidence_band="high" if conf >= 0.75 else "moderate",
            class_probabilities=probs,
            classifier_model_version=cls_ver,
            classifier_is_dev_model=True,
            title=title,
            total_processing_ms=rng.randint(140, 420),
            pipeline_trace=[
                {"stage": "image_uploaded", "label": "Image Uploaded", "duration_ms": 24, "status": "completed"},
                {"stage": "preprocessing", "label": "OpenCV Preprocessing", "duration_ms": 62, "status": "completed"},
                {"stage": "cnn_classification", "label": "CNN Classification", "duration_ms": 115, "status": "completed"},
                {"stage": "quality_assessment", "label": "Quality Assessment", "duration_ms": 38, "status": "completed"},
                {"stage": "regression_prediction", "label": "Regression Valuation", "duration_ms": 48, "status": "completed"},
                {"stage": "final_valuation", "label": "Saved to Database", "duration_ms": 287, "status": "completed"},
            ],
        )
        # Backdate across last 24 days so trend chart is rich & realistic
        ts = now - timedelta(days=(15 - idx) + rng.randint(0, 2), hours=rng.randint(1, 18))
        MaterialAssessment.objects.filter(id=assessment.id).update(created_at=ts, updated_at=ts)
        created_assessments.append(assessment)

    # Seed inventory items & batches
    for idx, (sub_code, stock, bay, grade) in enumerate([
        ("copper", 420.0, "Bay M-01", "premium"),
        ("aluminium", 980.0, "Bay M-02", "good"),
        ("pet", 1450.0, "Bay P-04", "good"),
        ("hdpe", 610.0, "Bay P-05", "good"),
        ("cardboard", 2150.0, "Bay F-01", "good"),
        ("clear_glass", 1280.0, "Bay G-02", "premium"),
        ("circuit_board", 165.0, "Vault E-01", "good"),
        ("cables", 340.0, "Vault E-02", "average"),
    ]):
        sub = subs[sub_code]
        rate = MaterialRate.objects.get(subtype=sub)
        center = centers[idx % len(centers)]
        InventoryItem.objects.get_or_create(
            recycling_center=center,
            subtype=sub,
            defaults={
                "quantity_kg": Decimal(str(stock)),
                "reserved_kg": Decimal(str(round(stock * 0.12, 1))),
                "storage_location": bay,
                "last_quality_grade": grade,
                "estimated_unit_value": rate.rate_per_kg,
            },
        )
        batch = MaterialBatch.objects.create(
            recycling_center=center,
            category=sub.category,
            subtype=sub,
            total_weight_kg=Decimal(str(round(stock * 0.45, 2))),
            average_quality_score=Decimal("83.50" if grade == "premium" else "76.20"),
            estimated_value=Decimal(str(round(stock * 0.45 * float(rate.rate_per_kg), 2))),
            status=["graded", "baled", "sorting", "intake"][idx % 4],
            storage_bay=bay,
            created_by=users[ROLE_CENTER_MANAGER],
        )
        batch.assessments.set(created_assessments[idx : idx + 2])

    # Seed purchase & sale transactions
    tx_specs = [
        ("purchase", "copper", 145.0, 6.40, "Northbridge Electrical Demolition"),
        ("sale", "copper", 120.0, 7.65, "Cascade Non-Ferrous Traders"),
        ("purchase", "pet", 410.0, 0.34, "Metro Beverage Depot"),
        ("sale", "aluminium", 320.0, 1.48, "Cascade Non-Ferrous Traders"),
        ("purchase", "circuit_board", 48.5, 8.90, "Pacific IT Asset Disposition"),
        ("sale", "cardboard", 680.0, 0.15, "Pacific Fiber & Polymer Co."),
    ]
    for idx, (t_type, sub_code, wt, price, counterparty) in enumerate(tx_specs):
        tx = Transaction.objects.create(
            tx_type=t_type,
            status="completed",
            subtype=subs[sub_code],
            recycling_center=centers[idx % len(centers)],
            scrap_dealer=dealers[idx % len(dealers)],
            weight_kg=Decimal(str(wt)),
            unit_price_per_kg=Decimal(str(price)),
            total_amount=Decimal(str(round(wt * price, 2))),
            counterparty_name=counterparty,
            recorded_by=users[ROLE_SCRAP_DEALER],
        )
        if t_type == "purchase":
            PurchaseRecord.objects.create(transaction=tx, supplier_name=counterparty)
        else:
            SalesRecord.objects.create(transaction=tx, buyer_name=counterparty)

    # Seed notifications & system configs
    for role_code, u in users.items():
        Notification.objects.create(
            recipient=u,
            title="Local AI Engine Ready",
            message="NumPy CNN Hybrid classifier and 5-model regression suite are loaded locally with zero external APIs.",
            level="success",
            category="ml",
            link="/models",
        )
        Notification.objects.create(
            recipient=u,
            title="Baseline Local Rates Active",
            message="All 31 material subtype rates are stored in the local database and editable by Super Administrators.",
            level="info",
            category="rates",
            link="/rates",
        )

    for key, val, desc, cat in [
        ("zero_external_api_policy", {"enforced": True, "offline_mode": True}, "Guarantees no third-party cloud APIs are called.", "security"),
        ("default_currency", {"code": "USD", "symbol": "$"}, "Display currency for administrator-maintained local rates.", "valuation"),
        ("classification_thresholds", {"high": 0.75, "moderate": 0.50}, "Confidence band cutoffs for review warnings.", "ml"),
        ("upload_policy", {"max_mb": 15, "extensions": ["jpg", "jpeg", "png", "webp"]}, "Local material image upload validation policy.", "security"),
    ]:
        SystemConfiguration.objects.get_or_create(
            key=key, defaults={"value_json": val, "description": desc, "category": cat, "updated_by": users[ROLE_SUPER_ADMIN]}
        )

    AuditLog.objects.create(
        user=users[ROLE_SUPER_ADMIN],
        action="system.seed",
        resource_type="Platform",
        resource_id="bootstrap",
        description="Initialized RecycLens AI roles, categories, local rates, trained ML models, and sample operational records.",
    )


def main() -> None:
    print("Seeding RecycLens AI database...")
    roles = seed_roles()
    org, centers, dealers, users = seed_orgs_and_users(roles)
    cats, subs = seed_materials(users[ROLE_SUPER_ADMIN])
    sync_trained_ml_models(users[ROLE_SUPER_ADMIN])
    seed_assessments_and_ops(org, centers, dealers, users, cats, subs)
    print(
        f"Done! Categories={MaterialCategory.objects.count()} | Subtypes={MaterialSubtype.objects.count()} | "
        f"Assessments={MaterialAssessment.objects.count()} | Inventory={InventoryItem.objects.count()} | "
        f"Transactions={Transaction.objects.count()}"
    )


if __name__ == "__main__":
    main()
