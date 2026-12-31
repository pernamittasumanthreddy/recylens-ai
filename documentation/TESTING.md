# RecycLens AI — Testing & Quality Assurance Guide

## Backend & ML Tests (Pytest)
```bash
python -m pytest tests -v
```
Tests run against an isolated in-memory SQLite database via `config.settings.test` and verify:
- Authentication, JWT issuance, registration, offline password reset tokens, and RBAC matrix
- End-to-end `POST /api/v1/valuation/analyze/` pipeline and manual inspector override
- Image magic-byte validation, aspect-ratio warnings, and safe preprocessing
- Pure NumPy CNN forward/backward loss reduction and hybrid probability outputs
- Category visual screening analyzers (plastic, metals, paper, glass, e-waste)
- Quality grading rubric weights and provenance notices
- Regression metrics (MAE, MSE, RMSE, R², K-Fold CV) and sensitivity uplift
- Inventory stock reservation/overdraft guards & transaction ledger margins
- Recovery recommendation rule branches (including battery safety & rejection)
- Local PDF, CSV, Excel, and audit log exporters

## Frontend Tests & Type-Check
```bash
npm --prefix frontend test
npm --prefix frontend run build
```

## Security & Offline Policy Audit
```bash
python scripts/audit_zero_external_apis.py
python scripts/verify_system.py
```

## Source-Code Metrics (No Inflation)
```bash
python scripts/loc_metrics.py
```
