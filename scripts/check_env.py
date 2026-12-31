"""Local environment readiness diagnostic for RecycLens AI."""

from __future__ import annotations

import importlib.util
import sys

REQUIRED = [
    "django",
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "django_filters",
    "cv2",
    "numpy",
    "pandas",
    "sklearn",
    "PIL",
    "matplotlib",
    "reportlab",
    "openpyxl",
    "joblib",
    "pytest",
]

OPTIONAL = ["torch", "tensorflow", "xgboost", "psycopg2", "celery", "redis"]


def main() -> None:
    print(f"Python: {sys.version.split()[0]}")
    missing_req = []
    for pkg in REQUIRED:
        ok = importlib.util.find_spec(pkg) is not None
        print(f"  [REQ] {pkg:<26} {'OK' if ok else 'MISSING'}")
        if not ok:
            missing_req.append(pkg)
    for pkg in OPTIONAL:
        ok = importlib.util.find_spec(pkg) is not None
        print(f"  [OPT] {pkg:<26} {'OK' if ok else 'not installed'}")
    if missing_req:
        print(f"\nMissing required packages: {', '.join(missing_req)}")
        sys.exit(1)
    print("\nAll required local Python packages are installed.")


if __name__ == "__main__":
    main()
