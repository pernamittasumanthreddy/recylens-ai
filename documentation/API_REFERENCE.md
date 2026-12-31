# RecycLens AI — API Reference (`/api/v1/`)

| Group | Endpoint | Description |
| :--- | :--- | :--- |
| Health | `GET /health/` | DB, ML engine, offline & zero-API status |
| Auth | `POST /auth/login/`, `/register/`, `/refresh/`, `/logout/` | JWT authentication & RBAC |
| Auth | `GET/PATCH /auth/me/`, `POST /auth/password-reset/{request,confirm}/` | Profile & offline password reset |
| Orgs | `/orgs/{organizations,centers,dealers}/` | Facilities & scrap dealers CRUD |
| Materials | `/materials/{categories,subtypes,rates,rate-history,images}/` | Taxonomy, local rates & validated uploads |
| Valuation | `POST /valuation/analyze/` | Complete 6-stage local AI pipeline |
| Valuation | `/valuation/assessments/`, `POST .../correct_classification/` | History & inspector override |
| ML Lab | `GET /ml/overview/`, `POST /ml/train/`, `/ml/{models,datasets,feedback}/` | Local model registry & training |
| Operations | `/inventory/{items,batches}/`, `/transactions/` | Stock, batches & purchase/sale records |
| Analytics | `GET /analytics/{overview,public-stats}/` | Live DB KPIs & charts |
| Reports | `GET /reports/assessments/:id/pdf/`, `/reports/export/{csv,excel}/` | Local PDF/CSV/Excel downloads |
| Governance | `/notifications/`, `/audit/{logs,config}/` | Alerts, audit trail & config |
