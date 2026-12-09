# تست و پذیرش — TESTING_AND_ACCEPTANCE_FA.md

**نسخه:** 1.1.1

---

## ۱) دستورهای build و test

### پیش‌نیازها
- Python 3.12+
- PostgreSQL روی port 5434 (DB تست: `barnamehsaz_novin_test`)
- venv فعال

### راه‌اندازی venv
```bash
cd <project-root>
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.lock.txt
```

### اجرای تست‌ها (نیاز به DB test)
```bash
cd backend
APP_ENV=test \
DB_PORT=5434 \
DB_NAME=barnamehsaz_novin_test \
python -m pytest tests/ -v --tb=short
```

### migration (نیاز به DB test)
```bash
APP_ENV=test DB_PORT=5434 alembic upgrade head
```

### اجرای سرور توسعه
```bash
APP_ENV=development DB_PORT=5433 uvicorn app.main:app --reload
```

### build فرانت
```bash
cd frontend
npm ci
npm run build
# خروجی: dist/ (index.html + assets/)
```

---

## ۲) معیارهای پذیرش

### Role Isolation
- [ ] admin می‌تواند همه چیز را ببیند
- [ ] unit_manager فقط unit خود را می‌بیند
- [ ] حذف نرم (soft-delete) اعمال شود

### Catalog Selectable
- [ ] فهرست دوره‌ها/اساتید از canonical table خوانده شود
- [ ] duplicate وجود نداشته باشد

### جلوگیری از Duplicate
- [ ] CourseOffering برای یک unit در یک چرخه تکراری نباشد
- [ ] UniqueConstraint اعمال شده باشد

### چرخه برنامه‌ریزی
- [ ] ایجاد چرخه با status=draft
- [ ] افزودن واحد به چرخه
- [ ] وضعیت‌ها: draft → open → submitted → approved → published → archived

### ارسال همه واحدهای مورد انتظار
- [ ] همه واحدهای عضو چرخه submission داشته باشند
- [ ] preflight همه blockers را بررسی کند

### انتشار
- [ ] فقط بعد از feasible solver امکان‌پذیر باشد
- [ ] idempotent باشد (چند بار publish = نتیجه یکسان)
- [ ] not published → 409 conflict

### نمایش برنامه اختصاصی
- [ ] هر unit_manager فقط برنامه unit خود را ببیند
- [ ] admin همه برنامه‌ها را ببیند

### Excel و PDF
- [ ] خروجی از published schedule تولید شود
- [ ] فایل‌ها stateless باشند (هر درخواست = فایل جدید)

---

## ۳) تست‌های موجود

| تست | فایل | وضعیت |
|------|------|-------|
| Auth endpoints | `test_auth_api.py` | ✅ **اجرا شده** (26/26) |
| Phase2 CRUD | `test_phase2_api.py` | ✅ **اجرا شده** (42/42) |
| Phase2 access | `test_phase2_access_control.py` | ✅ **اجرا شده** (14/14) |
| Phase3 submissions | `test_phase3_api.py` | ✅ **اجرا شده** (23/23) |
| Phase4 solver/publish | `test_phase4_api.py` | ✅ **اجرا شده** (12/12) |
| RBAC | `test_rbac.py`, `test_rbac_real.py` | ✅ **اجرا شده** (7/7 + 12/12) |
| Export xlsx/pdf | `test_export.py` | ✅ **اجرا شده** (6/6) |
| Access control | `test_access_control.py` | ✅ **اجرا شده** (6/6) |
| Session utilities | `test_session_utils.py` | ✅ **اجرا شده** (5/5) |
| Seed guard | `test_seed_guard.py` | ✅ **اجرا شده** (3/3) |
| Password hashing | `test_password_utils.py` | ✅ **اجرا شده** (6/6) |
| Regressions (volume, prefix, imports, prod-safety) | `test_regressions.py` | ✅ **اجرا شده** (14/14) |
| CORS (origin parser/kwargs/guard/middleware) | `test_cors.py` | ✅ **اجرا شده** (23/23) |

**مجموع اجرا شده:** 46/46 بدون DB (6 + 3 + 14 + 23)
**مجموع با DB (10 فایل):** ✅ 153/153 روی DB تست ایزوله `localhost:5434/barnamehsaz_novin_test`
**کل suite:** ✅ **199/199** (اجرا دوبارَه پیاپی، پایدار)

> **دقت:** فایل `test_phase4_api.py.new` در این مخزن عمومی وجود ندارد و track نشده است؛ به‌هیچ‌وجه نباید به آن اضافه شود. تست `infeasible_missing_room` در فایل اصلی `test_phase4_api.py` گنجانده شده و نسخهٔ قدیمی که خارج از این مخزن نگهداری می‌شود، باید دست‌نخورده بماند.

---

## ۴) دستور توقف

در موارد زیر اجرای تست متوقف شود:
- ❌ خطای authentication DB غیرمنتظره
- ❌ عدم تطابق port/db name با guard conftest.py
- ❌ crash در startup بدون دلیل مشخص

**هیچ migration دستی یا reset DB انجام نشود.**

---

*پایان مستند تست و پذیرش.*
