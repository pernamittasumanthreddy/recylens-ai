# RecycLens AI — Engineering Roadmap

## Completed in v1.0
- End-to-end local computer vision pipeline (NumPy CNN + OpenCV descriptor hybrid ensemble)
- 5-algorithm cross-validated regression engine with transparent formula ledger
- 14 modular Django REST apps, 5 RBAC roles, JWT rotation, offline password reset
- ReportLab PDF, CSV, and OpenPyXL Excel report generation
- Bespoke industrial-sustainability React/TypeScript UI with local studio imagery
- Docker Compose (PostgreSQL + Redis + Backend + Nginx Frontend) & CI checks

## Planned Next Milestones
1. **Real-World Facility Dataset Intake**: Replace bundled synthetic development images with audited, multi-lighting facility photographs and retrain using PyTorch/Keras GPU CNN.
2. **Async Inference Queue**: Enable Celery + Redis workers (`CELERY_ENABLED=True`) for bulk image batch uploads.
3. **PostgreSQL Scale Optimization**: Add materialized daily analytics views and table partitioning on `AuditLog` and `MaterialAssessment`.
4. **Hardware Integration**: Connect local USB industrial scales and barcode printers via browser WebSerial / local bridge daemon (zero cloud APIs).
