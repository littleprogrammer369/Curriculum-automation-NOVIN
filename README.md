# برنامه‌ساز نوین (Modern Programmer)

سامانهٔ برنامه‌ریزی هماهنگ، از منابع و فعالیت‌ها تا انتشار نسخه‌های قابل‌پیگیری.

## سریع شروع

```bash
# 1. استخراج بسته (ZIP)
mkdir -p /opt/barnamehsaz-novin && cd /opt/barnamehsaz-novin
unzip ~/downloads/barnamehsaz_novin_delivery.zip

# 2. محیط توسعه (Docker)
docker compose up -d

# 3. Alembic migration
cd backend
alembic upgrade head

# 4. بک‌اند (venv)
cd /opt/barnamehsaz-novin
python3.12 -m venv venv && source venv/bin/activate
pip install -r backend/requirements.lock.txt
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 5. فرانت‌اند
cd ../frontend
npm ci
npm run dev
```

- API Base: http://localhost:8000/api/v1
- Frontend dev: http://localhost:5173/barnamehsaz/
- Liveness: http://localhost:8000/api/v1/health

## پوشه‌بندی

```
.
├── backend/          # اپ FastAPI
│   ├── app/
│   │   ├── core/     # تنظیمات، امنیت، JWT، RBAC
│   │   ├── models/   # SQLAlchemy models
│   │   ├── routers/  # API endpoints
│   │   ├── schemas/  # Pydantic v2 schemas
│   │   └── services/ # solver, preflight, export
│   ├── alembic/      # 15 migration (0001-0015)
│   ├── scripts/      # seed و ابزارهای کمکی
│   └── tests/        # 13 فایل تست
├── frontend/         # React + TypeScript + Vite (base: /barnamehsaz/)
└── docker-compose.yml
```

## وضعیت تست‌ها

| دسته | وضعیت |
|---|---|
| بدون DB (password, seed-guard, regressions) | ✅ 17/17 |
| تست‌های DB (auth, phase2-4, RBAC, export) | ❌ اجرا نشده — نیاز به PostgreSQL |
| Migrations | ❌ اجرا نشده |

**قانون اول:** هیچ migration روی DB واقعی، هیچ deployment، restart، Apache، UFW، volumeهای موجود یا networkهای موجود انجام نمی‌شود. دیتابیس جدید، volume و credentialهای استقلال‌آمیز است.