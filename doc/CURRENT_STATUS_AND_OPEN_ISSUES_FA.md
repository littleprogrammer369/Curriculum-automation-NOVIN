# وضعیت فعلی و مسائل باز — CURRENT_STATUS_AND_OPEN_ISSUES_FA.md

**نسخه:** 2.0.0  
**تاریخ:** ۱۴۰۵/۱۰/۱۵ (2026-12-06)  
**وضعیت:** 📦 **تحویل نهایی (Final Handoff)**

---

## ۱) خلاصهٔ نهایی تحویل

| مورد | وضعیت |
|------|-------|
| کد بک‌اند (FastAPI + models + services + tests) | ✅ کامل، compile شده |
| کد فرانت (React + TypeScript + Vite) | ✅ کامل، build شده |
| Migrations (Alembic 0001–0015) | ✅ موجود، آمادهٔ اجرا |
| مستندات فارسی (۹ سند) | ✅ موجود |
| Docker Compose + .env.example | ✅ موجود |
| بستهٔ تحویل ZIP + SHA-256 | ✅ `delivery/barnamehsaz_novin_handoff.zip` |
| Git repo (`.repo-staging`) | ✅ branch `main`، tree clean — revision جاری: [صفحهٔ مخزن](https://github.com/littleprogrammer369/Curriculum-automation-NOVIN) |
| Node.js pin (`.nvmrc` + `engines`) | ✅ `.nvmrc`: 24، `engines`: `22 \|\| 24` |

---

## ۲) فعالیت‌های انجام‌شده

### کد
| ماژول | وضعیت | خطوط |
|--------|-------|-------|
| Backend models (base, phase2-4) | ✅ کامل | ~1100 خط |
| Backend routers (auth, phase2-4, export) | ✅ کامل | ~900 خط |
| Backend services (solver, preflight, stale, export) | ✅ کامل | ~700 خط |
| Frontend pages + components | ✅ کامل | ~1500 خط |
| Tests (12 فایل تست + 1 آرشیو) | ✅ نوشته شده | tests/*.py |
| Migrations (Alembic 0001–0015) | ✅ موجود | alembic/versions/ |
| .env.example | ✅ با placeholderهای امن | backend/.env.example |
| .nvmrc + engines | ✅ `.nvmrc`: 24، `engines`: `22 \|\| 24` | .nvmrc, frontend/package.json |

### مستندات موجود
| سند | مسیر |
|------|------|
| README تحویل | `doc/HANDOFF_README_FA.md` |
| معماری سیستم | `doc/SYSTEM_ARCHITECTURE_FA.md` |
| مدل داده و workflow | `doc/DATA_MODEL_AND_WORKFLOWS_FA.md` |
| وضعیت فعلی (این فایل) | `doc/CURRENT_STATUS_AND_OPEN_ISSUES_FA.md` |
| تست و پذیرش | `doc/TESTING_AND_ACCEPTANCE_FA.md` |
| استقرار Ubuntu 24 | `doc/DEPLOY_UBUNTU24_APACHE_POSTGRES_FA.md` |
| نقشهٔ راه | `doc/ROADMAP_FA.md` |
| ممیزی پاک‌سازی | `doc/CLEANUP_MANIFEST.md` |
| مرجع فنی | `doc/SYSTEM_REFERENCE_FA.md` |
| راهنمای کاربری | `doc/USER_GUIDE_FA.md` |

---

## ۳) موارد واقعاً تست‌شده

| مورد | نتیجه |
|------|-------|
| Compilation (Python + TS) | ✅ همه فایل‌ها بدون خطا |
| Guard conftest.py (port 5434) | ✅ فعال |
| Alembic env.py dotenv | ✅ تأیید شده |
| بدون DB: test_password_utils (6/6) | ✅ |
| بدون DB: test_seed_guard (3/3) | ✅ |
| بدون DB: test_regressions (14/14) | ✅ |
| بدون DB: test_cors (23/23) | ✅ |
| **مجموع بدون DB** | **✅ 46/46** |
| با DB: ۱۰ فایل تست (auth, phase2-4, RBAC, export, access) | ✅ **اجرا شده (153/153)** روی DB تست ایزوله (5434) |
| کل suite | ✅ **199/199** |
| Migrations اجرا روی DB واقعی | ✅ اجرا شده روی DB تست ایزوله (head=0015) |
| smoke test روی سرور | ❌ نیاز به deploy |

---

## ۴) Blockerهای باقی‌مانده

### ۴.۱ Database Authentication
```
FATAL: password authentication failed for user "barnamehsaz"
Target: localhost:5434/barnamehsaz_novin_test
```
**اقدام لازم DB Admin:**
```bash
psql -U barnamehsaz -h localhost -p 5434 -d barnamehsaz_novin_test
# در صورت failure → pg_hba.conf را بررسی کنید
```
> **به‌روزرسانی:** دسترسی به **DB تست ایزوله** (`localhost:5434/barnamehsaz_novin_test` روی کانتینر `barnamehsaz-postgres-test` / volume مستقل `project_postgres_test_data`) برقرار و تمام تست‌های DB (153/153) روی آن اجرا شده‌اند. این blocker هنوز برای **DB dev** (`5433`) در حالت مسدود باقی است.

### ۴.۲ Migrations
- **وضعیت:** روی DB تست ایزوله اجرا شده (`alembic upgrade head` → `0015 (head)`)؛ روی DB dev/production هنوز اجرا نشده
- آخرین migration: `0015_add_soft_delete_to_resources.py`
- **دستور اجرا:** `APP_ENV=test DB_PORT=5434 alembic upgrade head`

### ۴.۳ CORS در production (حل شد)
- **وضعیت:** کد اصلاح شد — `allow_origins=["*"]` دی‌فالت دیگر وجود ندارد
- **مهم (نتیجهٔ بررسی front-end):** کل front-end همین مخزن **هم‌مبدأ (same-origin)** است: درخواست‌ها relative (`/api/v1`)، auth با Bearer token و `credentials: "same-origin"`، و هیچ مصرف‌کنندهٔ cookie-auth یا cross-origin واقعی وجود ندارد (بررسی `src/lib/api.ts`، `src/lib/client.ts`، `vite.config.ts`).
- **راه‌حل:**
  - `backend/app/core/cors.py`: تابع خالص `build_cors_kwargs()` + `parse_cors_origins()`
  - `CORS_ALLOW_ORIGINS` خالی (دی‌فالت) → `allow_origins=[]`: هیچ cross-origin مجاز نیست (`Access-Control-Allow-Origin` صادر نمی‌شود). چون CORS روی درخواست‌های هم‌مبدأ اصلاً اعمال نمی‌شود، اپ production بدون allowlist **normal بالا می‌آید** و فقط cross-origin بسته است
  - `CORS_ALLOW_ORIGINS` پر → **فقط** originهای صریحِ تنظیم‌شده مجازند؛ wildcard و regex باز وجود ندارد
  - `allow_credentials` همیشه `False` است (auth بearer-token؛ وابستگی به cookie ندارد)
  - `_production_safety_check` دیگر CORS خالی را رد نمی‌کند (فقط placeholder `SECRET_KEY`/`DB_PASSWORD` و `APP_DEBUG=true` را)
- **تست‌ها:** `backend/tests/test_cors.py` — ۲۳ تست مستقل از DB (ASGI app کوچک با همان kwargs؛ بدون import `app.main` و بدون startup)
- **اقدام deploy-time:** deploy هم‌مبدأ (Vite dev-proxy یا reverse-proxy روی یک origin) به دامنهٔ CORS **نیاز ندارد**. فقط اگر مصرف‌کنندهٔ cross-origin واقعی اضافه شد، originهای صریح آن در `CORS_ALLOW_ORIGINS` قرار بگیرد.

---

## ۵) موارد اجرا‌نشده

| مورد | علت |
|------|-----|
| اجرای ۱۰ فایل تست DB | DB auth blocked |
| اعمال migrations | نیاز به DB access |
| smoke test روی سرور | نیاز به deploy |
| UI interaction test | نیاز به running server |
| تنظیم `CORS_ALLOW_ORIGINS` برای مصرف‌کنندهٔ cross-origin | فقط اگر cross-origin consumer اضافه شود؛ deploy هم‌مبدأ به دامنهٔ CORS نیاز ندارد |

---

## ۶) موارد تأییدنشده از کد

| ادعا | وضعیت تأیید |
|------|-------------|
| فیلتر CourseOffering بر اساس واحد | ⏳ کد موجود، تست اجرا نشده |
| گیت preflight/publish بر اساس واحدهای چرخه | ⏳ کد موجود، تست اجرا نشده |
| فیلتر برنامهٔ منتشرشده در APIها | ⏳ کد موجود، تست اجرا نشده |
| استفادهٔ مجدد از درس/استاد بدون duplicate | ⏳ کد موجود، تست اجرا نشده |
| رابط ویرایش/بایگانی چرخه | ⏳ کد موجود، تست اجرا نشده |
| guard تست برای DB تست پورت 5434 | ✅ تأیید شد |

---

## ۷) تحویل نهایی

| مورد | جزئیات |
|------|---------|
| ZIP تحویل | `delivery/barnamehsaz_novin_handoff.zip` |
| SHA-256 | `9635b7c3f12ed3ec296be7ff2b6b471e02121fc918a557fda18a6804b8c9d214` |
| تعداد فایل | ۱۶۵ entry |
| حجم فشرده | ~۴۲۵ KB |
| Git repo | `.repo-staging/` — branch `main`، tree clean — revision جاری: [صفحهٔ مخزن](https://github.com/littleprogrammer369/Curriculum-automation-NOVIN) |

---

*پایان گزارش نهایی تحویل.*