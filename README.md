# RecycLens AI — Automated Recyclable Material Value Estimator

**Recycling Intelligence Laboratory**: an end-to-end, locally executable platform combining Computer Vision (CNN hybrid classification), material quality assessment, multi-algorithm regression valuation, recovery recommendations, inventory/transaction management, and downloadable PDF/CSV/Excel reports.

> **Zero External API Policy:** Every inference step, image preprocessing pipeline, pricing ledger, regression prediction, report generator, and authentication workflow executes locally without calling any cloud or paid AI APIs.

---

## Core Architecture

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, GSAP, Recharts, Lucide React, React Router, Axios.
- **Backend:** Python 3.12, Django, Django REST Framework, SimpleJWT RBAC, Django Filter, ReportLab (PDF), OpenPyXL (Excel).
- **ML Engine:** Pure NumPy 2-block CNN (`Conv2D -> ReLU -> MaxPool -> SpatialPyramidPool -> Dense -> Softmax` with Adam backprop) + OpenCV multi-scale descriptor ensemble (`RandomForest` + `ExtraTrees`) + optional PyTorch/Keras CNN builders + 5-model regression benchmark (`Linear Regression`, `Decision Tree`, `Random Forest`, `Gradient Boosting`, `XGBoost`).
- **Database:** PostgreSQL in Docker/production (`DB_ENGINE=postgresql`), with SQLite default for frictionless local development.

---

## Seeded Local Accounts

All seeded accounts share the local development password: **`RecycLens@2026`**

| Role | Email |
| :--- | :--- |
| Super Administrator | `admin@recyclens.local` |
| Recycling Center Manager | `manager@recyclens.local` |
| Material Inspector | `inspector@recyclens.local` |
| Scrap Dealer | `dealer@recyclens.local` |
| Customer | `customer@recyclens.local` |

---

## Local Quickstart

```bash
# 1. Train local CNN hybrid classifier & all 5 regression models
python scripts/train_all_models.py

# 2. Apply migrations & seed database
python backend/manage.py migrate
python scripts/seed_database.py

# 3. Start backend API (http://127.0.0.1:8000)
python backend/manage.py runserver 8000

# 4. Start frontend dev server (http://localhost:5173)
npm --prefix frontend install
npm --prefix frontend run dev
```

## Docker Compose (PostgreSQL + Redis + Backend + Nginx Frontend)

```bash
docker compose up --build
```

## Testing & Verification

```bash
pytest -q
python scripts/loc_metrics.py
```

---

## Transparency Notice

- Active development models were trained on clearly labelled synthetic sample datasets (`is_development_data=True`) strictly to verify offline training and inference pipelines.
- Material rates are baseline administrator-maintained local records stored in the database — **never** presented as live external market quotes.
- Visual quality metrics from photographs are explicitly labeled as screening estimates and cannot determine exact chemical purity, moisture percentage, or internal composition.
