# برنامه‌ساز نوین (Modern Programmer)

سامانهٔ برنامه‌ریزی هماهنگ، از منابع و فعالیت‌ها تا انتشار نسخه‌های قابل‌پیگیری.

## پیش‌نیازها

| نرم‌افزار | نسخه |
|-----------|------|
| Python | 3.12+ |
| Node.js | 24.x (توصیه‌شده) / 22.x (پشتیبانی) — `.nvmrc`: 24، `engines`: `22 \|\| 24` |
| PostgreSQL | 16+ (تست روی port 5434) |

## شروع با Git (روش اصلی)

```bash
# 1. clone مخزن
git clone git@github.com:littleprogrammer369/Curriculum-automation-NOVIN.git
cd Curriculum-automation-NOVIN

# 2. محیط توسعه (Docker)
docker compose up -d

# 3. Alembic migration
cd backend
alembic upgrade head

# 4. بک‌اند (venv)
cd ..
python3.12 -m venv venv && source venv/bin/activate
pip install -r backend/requirements.lock.txt
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 5. فرانت‌اند
cd ../frontend
nvm use        # یا: nvm install && nvm use (بر اساس .nvmrc)
npm ci
npm run dev
```

> **روش جایگزین (ZIP):** بستهٔ `barnamehsaz_novin_handoff.zip` برای توزیع بدون Git در دسترس است (فقط در `delivery/`، **نه** در مخزن Git). روش رسمی، clone مخزن است.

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
│   └── tests/        # ۱۵ فایل تست (۱۴ ماژول تست + conftest)
├── frontend/         # React + TypeScript + Vite (base: /barnamehsaz/)
├── doc/              # مستندات فارسی
└── docker-compose.yml
```

## وضعیت تست‌ها

### بدون DB (۳۷ تست)

| فایل | تست‌ها | وضعیت |
|------|--------|-------|
| `test_password_utils.py` | ۶ | ✅ اجرا شده |
| `test_seed_guard.py` | ۳ | ✅ اجرا شده |
| `test_regressions.py` | ۱۴ | ✅ اجرا شده |
| `test_cors.py` | ۱۴ | ✅ اجرا شده |
| **مجموع** | **۳۷** | **✅ 37/37** |

> اجرای بدون DB (bypass conftest):
> ```bash
> cd backend
> python3 -m pytest tests/test_password_utils.py tests/test_seed_guard.py tests/test_regressions.py tests/test_cors.py -v --noconftest
> ```

> **توضیح اختلاف ۱۷/۱۷ با ۳۷/۳۷:** گزارش‌های قبلی `test_regressions.py` را ۸ تست می‌دادند، در حالی که فایل فعلی ۱۴ تست دارد (۶ تست `TestProductionSafetyCheck` در اواخر توسعه اضافه شده‌اند). به‌علاوه `test_cors.py` (۱۴ تست، ASGI app کوچک و مستقل از DB، بدون import `app.main`) به مجموعهٔ بدون-DB اضافه شده است. مجموع واقعی: ۶+۳+۱۴+۱۴ = **۳۷**.

### با DB (نیاز به PostgreSQL)

| دسته | وضعیت |
|---|---|
| تست‌های DB (auth, phase2-4, RBAC, export, access) | ❌ اجرا نشده — نیاز به PostgreSQL روی port 5434 |
| Migrations (alembic upgrade) | ❌ اجرا نشده — نیاز به DB access |

**قانون اول:** هیچ migration روی DB واقعی، هیچ deployment، restart، Apache، UFW، volumeهای موجود یا networkهای موجود انجام نمی‌شود. دیتابیس جدید، volume و credentialهای استقلال‌آمیز است.