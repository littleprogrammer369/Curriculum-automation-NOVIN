# README تحویل — برنامه‌ساز نوین (HANDOFF_README_FA.md)

**نسخه:** 1.0.0  
**تاریخ:** ۱۴۰۵/۰۸/۲۰ (2026-11-11)  
**پروژه:** BarnamehSaz Novin — سامانهٔ برنامه‌ریزی منابع دانشگاهی

---

## هدف بسته

این بسته، سورس کامل «برنامه‌ساز نوین» را شامل می‌شود تا توسعه‌دهندهٔ بعدی بتواند:

1. کد را بخواند و بفهمد
2. محیط توسعه را راه‌اندازی کند
3. تغییرات لازم را اعمال کند
4. مستندسازی موجود را مطالعه کند
5. مراحل بعدی roadmap را دنبال کند

---

## ساختار پوشه‌ها

```
barnamehsaz_novin_handoff/
│
├── backend/                    # سرور FastAPI + پایگاه‌داده
│   ├── app/
│   │   ├── routers/           # API endpoints (Phase 2-4, Export, Auth)
│   │   ├── services/          # Business logic (solver, preflight, stale, export)
│   │   ├── models/            # SQLAlchemy ORM models
│   │   ├── schemas/           # Pydantic models for requests/responses
│   │   ├── security/          # JWT auth, password hashing
│   │   ├── core/config.py     # Settings from env vars
│   │   └── database.py        # DB connection setup
│   ├── alembic/               # Migration scripts
│   ├── tests/                 # pytest test suite
│   ├── scripts/               # Utility scripts (seed_demo_accounts.py)
│   ├── .env.example           # محیط متغیرها (بدون secret)
│   ├── pyproject.toml         # Python dependencies
│   └── requirements.lock.txt  # نسخه‌های قفل‌شده
│
├── frontend/                   # React + TypeScript + Vite
│   ├── src/
│   │   ├── pages/             # UI pages (Dashboard, Cycles, etc.)
│   │   ├── components/        # Reusable UI components
│   │   ├── lib/               # API client, auth, utilities
│   │   ├── layouts/           # App shell layout
│   │   └── main.tsx           # Entry point
│   ├── package.json           # npm dependencies
│   └── tsconfig.json          # TypeScript config
│
├── doc/                        # مستندات فارسی پروژه
│   ├── HANDOFF_README_FA.md   # این فایل
│   ├── SYSTEM_ARCHITECTURE_FA.md
│   ├── DATA_MODEL_AND_WORKFLOWS_FA.md
│   ├── CURRENT_STATUS_AND_OPEN_ISSUES_FA.md
│   ├── TESTING_AND_ACCEPTANCE_FA.md
│   ├── DEPLOY_UBUNTU24_APACHE_POSTGRES_FA.md   # legacy (Apache/systemd؛ فقط ارجاع)
│   ├── DEPLOY_UBUNTU26_FA.md                   # استقرار/تست Ubuntu 26 + Docker Compose (VM)
│   ├── ROADMAP_FA.md
│   ├── CLEANUP_MANIFEST.md    # فهرست پاک‌سازی
│   ├── SYSTEM_REFERENCE_FA.md # مرجع فنی (موجود)
│   └── USER_GUIDE_FA.md       # راهنمای کاربری (موجود)
│
└── delivery_manifest.txt      # فهرست محتویات + SHA-256
```

---

## ترتیب خواندن مستندات

1. **این فایل** (`HANDOFF_README_FA.md`) — شروع اینجا است
2. **SYSTEM_ARCHITECTURE_FA.md** — معماری کلی
3. **DATA_MODEL_AND_WORKFLOWS_FA.md** — مدل داده و گردش کار
4. **CURRENT_STATUS_AND_OPEN_ISSUES_FA.md** — وضعیت فعلی
5. **TESTING_AND_ACCEPTANCE_FA.md** — تست و پذیرش
6. **DEPLOY_UBUNTU24_APACHE_POSTGRES_FA.md** — legacy (Apache/systemd؛ فقط ارجاع)
7. **DEPLOY_UBUNTU26_FA.md** — استقرار و تست Ubuntu 26.04 + Docker Compose (VM تست)
8. **ROADMAP_FA.md** — مراحل بعدی

---

## شروع امن کار

### پیش‌نیازها
- Ubuntu Server 24.04 یا جدیدتر
- PostgreSQL 16+
- Python 3.12+
- Node.js 24.x (توصیه‌شده) / 22.x (پشتیبانی) — `.nvmrc`: 24، `engines`: `22 || 24`
- Apache 2.4+ (برای reverse proxy)

### گام اول: راه‌اندازی DB تست
```bash
# استفاده از پورت 5434 برای DB تست (هرگز 5433)
DB_PORT=5434 DB_NAME=barnamehsaz_novin_test python -m pytest --co
```

### گام دوم: اجرای تست‌ها
```bash
cd backend
python -m pytest tests/ -v
```

### گام سوم: migration
```bash
APP_ENV=development alembic upgrade head
```

---

## هشدارهای مهم

⚠️ **هیچ‌گاه `.env` واقعی را در GIT نگذارید.**
⚠️ **هرگز DB production را reset نکنید.**
⚠️ **هیچ migrated دستی بدون اجازهٔ مدیر DB اجرا نکنید.**
⚠️ **تست‌های auth باید روی پورت 5434 انجام شوند.**

---

*پایان README تحویل.*
