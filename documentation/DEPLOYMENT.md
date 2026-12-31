# RecycLens AI — Deployment Guide

## Option 1: Docker Compose (Recommended for PostgreSQL + Redis)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend (Nginx): `http://localhost:5173`
- Backend API: `http://localhost:8000/api/v1/`
- Health Check: `http://localhost:8000/api/v1/health/`

## Option 2: Direct Local Execution (Offline-Friendly)
1. Install Python dependencies (`pip install -r backend/requirements.txt`).
2. Train local models (`python scripts/train_all_models.py`).
3. Run migrations & seed (`python backend/manage.py migrate && python scripts/seed_database.py`).
4. Run backend (`python backend/manage.py runserver 8000`).
5. Install & run frontend (`npm --prefix frontend install && npm --prefix frontend run dev`).
6. Create local DB backups anytime with `python scripts/backup_db.py`.
