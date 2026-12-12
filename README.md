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

## استقرار و تست با Docker Compose (Ubuntu 26.04)

برای VM تست (دیتابیس تازه و خالی، بدون seed/حساب پیش‌فرض، ساخت admin با CLI امن):
**`doc/DEPLOY_UBUNTU26_FA.md` + `docker-compose.test.yml`**. راهنمای Apache/systemd (`DEPLOY_UBUNTU24_...`) **legacy** است.

> **محدودیت PWA:** `manifest`/`service worker`/`icon` ندارد → **آمادهٔ نصب نیست**؛ دادهٔ خصوصی/API cache نمی‌شود. جزئیات در راهنمای 26.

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
│   ├── scripts/      # seed و ابزارهای کمکی (+ bootstrap_admin.py: ساخت admin امن)
│   ├── tests/        # ۱۵ فایل تست (۱۴ ماژول تست + conftest)
│   └── Dockerfile.backend   # تصویر کانتینر backend (uvicorn)
├── frontend/         # React + TypeScript + Vite (base: /barnamehsaz/)
│   └── Dockerfile.frontend  # تصویر کانتینر frontend (build + vite preview)
├── doc/              # مستندات فارسی (+ DEPLOY_UBUNTU26_FA.md: راهنمای تست)
├── docker-compose.yml          # dev (postgres dev/test)
└── docker-compose.test.yml     # stack تست: postgres خالی + backend + frontend
```

## وضعیت تست‌ها

### بدون DB (۴۶ تست)

| فایل | تست‌ها | وضعیت |
|------|--------|-------|
| `test_password_utils.py` | ۶ | ✅ اجرا شده |
| `test_seed_guard.py` | ۳ | ✅ اجرا شده |
| `test_regressions.py` | ۱۴ | ✅ اجرا شده |
| `test_cors.py` | ۲۳ | ✅ اجرا شده |
| **مجموع** | **۴۶** | **✅ 46/46** |

> اجرای بدون DB (دقیقاً و فقط همین ۴ فایل؛ ۶+۳+۱۴+۲۳ = ۴۶):
> ```bash
> cd backend
> python3 -m pytest tests/test_password_utils.py tests/test_seed_guard.py tests/test_regressions.py -v --noconftest
> python3 -m pytest tests/test_cors.py -v --noconftest   # روش ایزوله: ASGI app کوچک، بدون app.main و DB
> ```
>
> **دربارهٔ `--noconftest`:** `conftest.py` fixtureهای وابسته به PostgreSQL تست (port 5434) را تعریف می‌کند؛ `--noconftest` فقط از بارگیری این conftest جلوگیری می‌کند، چون هر ۴ تست بالا به‌طور کامل بدون DB و بدون `app.main` اجرا می‌شوند. این **دورزدن یک باگ در conftest نیست** — conftest برای تست‌های DB لازم است و دست‌نخورده می‌ماند.

> **توضیح شمارها:** گزارش‌های قبلی ۱۷/۱۷ و ۲۳/۲۳ (و ۳۷/۳۷) را می‌دادند؛ شمار فعلی **۴۶/۴۶** است: `test_cors.py` ۲۳ تست دارد (۱۴ تست پایه + ۹ تست اعتبارسنجی origin از hardening wildcard/URL) و `test_regressions.py` ۱۴ تست.

### با DB (نیاز به PostgreSQL)

| دسته | وضعیت |
|---|---|
| تست‌های DB (۱۰ فایل: access_control, auth, export, p2ac, phase2, phase3, phase4, rbac, rbac_real, session_utils) | ✅ اجرا شده (153/153) — روی DB تست ایزوله `localhost:5434/barnamehsaz_novin_test` |
| کل suite (199 تست) | ✅ 199/199 |
| Migrations (alembic upgrade 0001→0015) | ✅ اجرا شده روی DB تست (head=0015) |

**قانون اول:** هیچ migration روی DB واقعی، هیچ deployment، restart، Apache، UFW، volumeهای موجود یا networkهای موجود انجام نمی‌شود. دیتابیس جدید، volume و credentialهای استقلال‌آمیز است.