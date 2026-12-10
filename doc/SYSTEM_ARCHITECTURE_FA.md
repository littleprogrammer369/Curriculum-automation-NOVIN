# معماری سامانه — SYSTEM_ARCHITECTURE_FA.md

**نسخه:** 1.0.0  
**تاریخ:** ۱۴۰۵/۰۸/۲۰ (2026-11-11)  
**منبع:** خوانده‌شده از کد سورس

**پیوند اسناد مرتبط:**
- مدل داده و گردش‌کار (فهرست کامل جداول + workflow): `doc/DATA_MODEL_AND_WORKFLOWS_FA.md`
- مرجع اسکیمای DB و جداول (بخش ۸): `doc/SYSTEM_REFERENCE_FA.md`
- دیاگرام‌های قابل‌نمایش (Mermaid): `doc/diagrams/DIAGRAMS_FA.md` (architecture.mmd + workflow.mmd)

---

## ۱) نمای کلی

سامانهٔ برنامه‌ساز نوین یک اپلیکیشن وب دو‌لایه است:

```
┌─────────────────────────────────────────────────────────────┐
│                     کلاینت (Frontend)                       │
│  React 18 + TypeScript + Vite + react-router-dom            │
│  src/pages/, src/components/, src/lib/                      │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP REST API (JSON)
                           │ Base: http://localhost/api/v1
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              سرور (Backend — FastAPI)                         │
│  Python 3.12 + FastAPI + Uvicorn                            │
│  routers/: phase2, phase3, phase4, export, auth             │
│  services/: solver (OR-Tools), preflight, stale, export     │
│  models/: base, phase2, phase3, phase4                      │
└──────────────────────────┬──────────────────────────────────┘
                           │ SQLAlchemy ORM
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              پایگاه‌داده (PostgreSQL)                         │
│  port 5433 = dev (barnamehsaz_novin_dev)                   │
│  port 5434 = test (barnamehsaz_novin_test)                  │
│  migrations: Alembic                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## ۴) اجزای کلیدی

### Solver Service (`backend/app/services/solver.py`)
- استفاده از **OR-Tools CP-SAT** (Global Solver)
- ورودی: snapshot immutable از چرخه قبل از solve
- خروجی: feasible / infeasible / failed
- ذخیره assignments در جدول `solver_assignments`
- محاسبه objective score (وزنی: instructor load + room waste)

### Preflight Service (`backend/app/services/preflight.py`)
- بررسی block/warning قبل از submit
- Blocker‌ها: CYCLE_NOT_SOLVABLE, UNIT_UNJOINED, SUBMISSION_MISSING, SHARED_OFFERING_STALE, Q12_RESOURCES_NOT_NOMINATED
- Warning‌ها: NO_RESOURCE_AVAILABILITY, RESOURCE_HEAVILY_COMMITTED

### Stale Detection (`backend/app/services/stale.py`)
- شناسایی offerings که داده‌های پایه‌شان تغییر کرده
- علامت‌گذاری published schedule به عنوان stale

### Export Services
- **Excel**: `backend/app/services/export_excel.py` — استفاده از openpyxl
- **PDF**: `backend/app/services/export_pdf.py` — استفاده از reportlab

---

## ۵) مقادیر کلیدی

| پارامتر | مقدار | منبع |
|---------|-------|------|
| API Prefix | `/api/v1` | `app/core/config.py` |
| Default DB Port (dev) | `5433` | `app/core/config.py` |
| Default DB Port (test) | `5434` | `tests/conftest.py` guard |
| DB Name (dev) | `barnamehsaz_novin_dev` | `app/core/config.py` |
| DB Name (test) | `barnamehsaz_novin_test` | `tests/conftest.py` guard |
| Secret Key env var | `SECRET_KEY` | `.env.example` |
| Token Expire (min) | `30` | `app/core/config.py` |
| Min Password Length | `8` | `app/core/config.py` |
| Hash Algorithm | `argon2id` | `app/core/config.py` |
| Rate Limit Window | `15 min` | `main.py` |
| Rate Limit Max Fails | `5` | `main.py` |

---

## ۶) محدودیت‌ها

- solver فقط ۳ حالت دارد: feasible / infeasible / failed
- export stateless است — هر بار workbook/pdf جدید می‌سازد
- auth: JWT access + refresh token با rotation
- DB: PostgreSQL با Alembic migration
- CORS: `CORS_ALLOW_ORIGINS` (allowlist صریح؛ default خالی = no cross-origin approval؛ `allow_credentials=False`)

---

*پایان معماری سامانه.*

---

## ۲) لایه‌های فنی

### لایهٔ رابط کاربری (Frontend)
| مؤلفه | نسخه | منبع |
|--------|------|------|
| React | 18.3.1 | `frontend/package.json` |
| TypeScript | 5.6.3 | `frontend/package.json` |
| Vite | 5.4.11 | `frontend/package.json` |
| react-router-dom | 6.28.0 | `frontend/package.json` |
| playwright-test | ^1.65.0 | `frontend/package.json` (dev) |

**مسیر اصلی:** `frontend/src/App.tsx`

### لایهٔ API (Backend)
| مؤلفه | نسخه | منبع |
|--------|------|------|
| FastAPI | ≥0.115.0 | `backend/pyproject.toml` |
| Uvicorn | ≥0.30.0 | `backend/pyproject.toml` |
| SQLAlchemy | ≥2.0.35 | `backend/pyproject.toml` |
| Alembic | ≥1.14.0 | `backend/pyproject.toml` |
| psycopg2-binary | ≥2.9.9 | `backend/pyproject.toml` |
| OR-Tools | ≥9.15 | `backend/pyproject.toml` (locked: 9.15.6755) |
| argon2-cffi | ≥24.0.0 | `backend/pyproject.toml` |

### لایهٔ پایگاه‌داده
- **PostgreSQL** با driver `psycopg2-binary`
- **Connection URL** از env vars ساخته می‌شود:
  ```
  postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}
  ```
