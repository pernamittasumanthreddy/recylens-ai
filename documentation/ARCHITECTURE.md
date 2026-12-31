# RecycLens AI — System Architecture

## Monorepo Layout
- `frontend/` — Industrial sustainability React + TypeScript SPA featuring the animated Recycling Intelligence Laboratory landing page and full authenticated operations workspace.
- `backend/` — Modular Django REST Framework backend with 14 domain apps (`core`, `accounts`, `organizations`, `materials`, `classification`, `quality`, `recommendations`, `valuation`, `inventory`, `transactions`, `analytics`, `reports`, `notifications`, `audit`).
- `ml_engine/` — Independent local ML engine providing OpenCV preprocessing, deterministic augmentation, pure NumPy CNN + descriptor ensemble classification, visual quality screening, 5-regressor CV benchmarking, and JSON model registry.
- `scripts/` — Training orchestrator, idempotent database seeder, local backup helper, and verified source-code LOC counter (`loc_metrics.py`).
- `docker/` — Backend Dockerfile, multi-stage Nginx frontend Dockerfile, and reverse-proxy config.

## End-to-End Analysis Pipeline
`Upload -> SHA-256 Validation -> OpenCV CLAHE Preprocessing -> Local CNN Hybrid Classification -> Quality Assessment -> Unit Conversion -> Local Rate Lookup -> Regression Value Prediction -> Recovery Recommendation -> DB Persistence -> Audit Log -> PDF/CSV/Excel Report`
