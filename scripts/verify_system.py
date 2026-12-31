"""Single-command system readiness verification for RecycLens AI."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "backend")):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

import django

django.setup()

from django.db import connection

from apps.accounts.models import Role
from apps.materials.models import MaterialCategory, MaterialRate
from ml_engine.utils.registry import get_active_model_entry


def main() -> None:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    cls_entry = get_active_model_entry("classification")
    reg_entry = get_active_model_entry("regression")
    print(f"DB connection: OK")
    print(f"Roles seeded: {Role.objects.count()}")
    print(f"Categories seeded: {MaterialCategory.objects.count()}")
    print(f"Local rates seeded: {MaterialRate.objects.count()}")
    print(f"Active classifier: {cls_entry['version'] if cls_entry else 'UNTRAINED'}")
    print(f"Active regressor: {reg_entry['version'] if reg_entry else 'FORMULA_ONLY'}")


if __name__ == "__main__":
    main()
