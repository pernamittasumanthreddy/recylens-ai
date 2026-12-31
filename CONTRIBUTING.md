# Contributing to RecycLens AI

## Branching Strategy
- `main`: Production-ready milestones.
- `develop`: Active integration branch.
- `feature/<topic>`: Focused, independently reviewable pull requests targeting `develop`.

## Commit Convention
Use conventional prefixes: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `perf:`, `security:`, `ui:`, `chore:`.

## Quality Gates
1. Zero external cloud/AI API calls (`python scripts/audit_zero_external_apis.py`).
2. All pytest backend & ML tests pass (`python -m pytest tests -v`).
3. Frontend tests & TypeScript build pass (`npm --prefix frontend test && npm --prefix frontend run build`).
4. Never fabricate model accuracy, market prices, or LOC metrics.
