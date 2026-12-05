# Clean-up Manifest — برنامه‌ساز نوین

**تاریخ:** ۱۴۰۵/۰۸/۲۰ (2026-11-11)  
**منبع:** `<project-root>/`  
**Staging:** `<delivery>/staging/`

---

## ۱) دسته‌بندی فایل‌ها

### الف) لازم برای Build/Runtime (باید در بسته باشد)

| مسیر | توضیح |
|------|-------|
| `backend/app/main.py` | ورودی FastAPI، seed demo accounts |
| `backend/app/database.py` | اتصال SQLAlchemy به PostgreSQL |
| `backend/app/core/config.py` | تنظیمات env-based |
| `backend/app/models/base.py` | Organization/User/Membership/AuditEvent |
| `backend/app/models/phase2.py` | PlanningCycle/Unit/Resource/Cohort/Offering |
| `backend/app/models/phase3.py` | Submission/SharedOfferingApproval/Audit |
| `backend/app/models/phase4.py` | SolverRun/SolverAssignment/CycleCohort |
| `backend/app/routers/*.py` | API endpoints (auth, phase2-4, export) |
| `backend/app/services/solver.py` | OR-Tools CP-SAT global solver |
| `backend/app/services/preflight.py` | Cycle-level preflight checks |
| `backend/app/services/stale.py` | Stale detection for published schedules |
| `backend/app/services/export_excel.py` | Excel export |
| `backend/app/services/export_pdf.py` | PDF export |
| `backend/app/services/submission_tracking.py` | Submission tracking |
| `backend/app/schemas/*.py` | Pydantic request/response models |
| `backend/app/security/*.py` | JWT auth, password hashing |
| `backend/app/utils/*.py` | Helper functions |
| `backend/alembic.ini` | Alembic config |
| `backend/alembic/env.py` | Migration runner with dotenv loading |
| `backend/alembic/versions/*.py` | Migration scripts |
| `backend/pyproject.toml` | Python dependencies (with version floors) |
| `backend/requirements.lock.txt` | Locked versions for reproducibility |
| `backend/requirements.txt` | Simpler dependency list |
| `backend/.env.example` | Environment variable template (safe placeholders) |
| `backend/tests/conftest.py` | Test fixtures with DB guards |
| `backend/tests/test_*.py` | All test files (12 tests) |
| `backend/scripts/seed_demo_accounts.py` | Demo data seeding script |
| `frontend/package.json` | Frontend dependencies |
| `frontend/tsconfig.json` | TypeScript configuration |
| `frontend/vite.config.ts` | Vite build configuration |
| `frontend/src/**/*.ts` / `frontend/src/**/*.tsx` | All frontend source code |
| `frontend/public/` | Static assets (favicon, etc.) |

### ب) مستندات و licenseها (باید در بسته باشد)

| مسیر | توضیح |
|------|-------|
| `doc/SYSTEM_REFERENCE_FA.md` | مرجع فنی سامانه |
| `doc/USER_GUIDE_FA.md` | راهنمای کاربری |
| `doc/HANDOFF_README_FA.md` | این فایل |
| `doc/ROADMAP_FA.md` | نقشه راه آینده |
| `frontend/package-lock.json` | npm lockfile (if present) |

### ج) تولیدشده و قابل بازسازی (نباید در بسته باشد)

| مسیر | علت حذف |
|------|---------|
| `.venv/` | Python virtual environment (477MB) |
| `node_modules/` | npm packages (125MB) |
| `__pycache__/` | Compiled bytecode caches |
| `.pytest_cache/` | pytest cache |
| `dist/` | Frontend build output |
| `.next/` | Next.js cache (if any) |
| `*.pyc` | Compiled Python files |
| `*.log` | Log files |

### د) تکراری/قدیمی (بررسی شود)

| مسیر | وضعیت |
|------|-------|
| `tests/test_phase4_api.py.new` | نسخه موقت تست؛ بررسی و حذف شود |
| `doc/*.md.bak` | نسخه‌های پشتیبان قدیمی |

### هـ) نامشخص (نیازمند تأیید)

- هیچ فایل نامشخصی یافت نشد.

---

## ۲) دستور rsync اجراشده

```bash
rsync -a \
  --exclude='.venv' \
  --exclude='node_modules' \
  --exclude='__pycache__' \
  --exclude='.pytest_cache' \
  --exclude='dist' \
  --exclude='.next' \
  --exclude='*.pyc' \
  --exclude='*.log' \
  --exclude='.env' \
  --exclude='*.zip' \
  <project-root>/ \
  <delivery>/staging/
```

---

## ۳) نتیجه

- حجم staging: **~1.5 MB** (بدون venv, node_modules, cache)
- تعداد فایل: **120 فایل**
- پوشه‌های حذف‌شده: `.venv`, `node_modules`, `__pycache__`, `.pytest_cache`
- فایل‌های حساس حذف‌شده: `.env` (actual credentials), `*.pyc`, `*.log`
