# وضعیت فعلی و مسائل باز — CURRENT_STATUS_AND_OPEN_ISSUES_FA.md

**نسخه:** 1.0.0  
**تاریخ:** ۱۴۰۵/۰۸/۲۰ (2026-11-11)

---

## ۱) فعالیت‌های انجام‌شده

### کد (تماماً compile شده ✅)
| ماژول | وضعیت | خطوط |
|--------|-------|-------|
| Backend models (base, phase2-4) | ✅ کامل | ~1100 خط |
| Backend routers (auth, phase2-4, export) | ✅ کامل | ~900 خط |
| Backend services (solver, preflight, stale, export) | ✅ کامل | ~700 خط |
| Frontend pages + components | ✅ کامل | ~1500 خط |
| Tests (12 تست) | ✅ نوشته شده | tests/*.py |
| Migrations (Alembic) | ✅ موجود | alembic/versions/ |
| .env.example | ✅ با placeholderهای امن | backend/.env.example |

### مستندات موجود
| سند | مسیر |
|------|------|
| مرجع فنی | `doc/SYSTEM_REFERENCE_FA.md` |
| راهنمای کاربری | `doc/USER_GUIDE_FA.md` |
| ممیزی پاک‌سازی | `doc/CLEANUP_MANIFEST.md` |
| مرور workflow دسترسی | `doc/ACCESS_WORKFLOW_REVIEW.md` |

---

## ۲) موارد واقعاً تست‌شده

| مورد | نتیجه |
|------|-------|
| Compilation | ✅ همه فایل‌ها بدون خطا compile می‌شوند |
| Guard conftest.py | ✅ guard port+name فعال است |
| Alembic env.py config | ✅ dotenv load اضافه شد |
| DB connection from app | ❌ auth failed (port 5434) |
| Test execution | ❌ **0/12** — مسدود به دلیل DB |

---

## ۳) blockerها

### masdood: Database Authentication
```
FATAL: password authentication failed for user "barnamehsaz"
Target: localhost:5434/barnamehsaz_novin_test
Driver: psycopg2-binary
Status: BLOCKED (requires DB admin action)
```

**اقدام لازم DB Admin:**
```bash
psql -U barnamehsaz -h localhost -p 5434 -d barnamehsaz_novin_test
# اگر fail شد → pg_hba.conf را بررسی کنید
```

### Migration Revision Status
- **وضعیت:** نامشخص/بررسی‌نشده (چون اتصال DB نداریم)
- آخرین migration شناخته‌شده: `0014_add_unit_id_to_memberships.py`

---

## ۴) موارد اجرا‌نشده

| مورد | علت |
|------|-----|
| اجرای 12 تست | DB auth blocked |
| اعمال migration ها | نیاز به DB access |
| smoke test روی سرور | نیاز به deploy |
| UI interaction test | نیاز به running server |

---

## ۵) موارد تأییدنشدہ از کد

| ادعا | وضعیت تأیید |
|------|-------------|
| فیلتر CourseOffering بر اساس واحد | ⏳ کد موجود، تست اجرا نشده |
| گیت preflight/publish بر اساس واحدهای چرخه | ⏳ کد موجود، تست اجرا نشده |
| فیلتر برنامه منتشرشده در APIها | ⏳ کد موجود، تست اجرا نشده |
| استفاده مجدد از درس/استاد بدون duplicate | ⏳ کد موجود، تست اجرا نشده |
| رابط ویرایش/بایگانی چرخه | ⏳ کد موجود، تست اجرا نشده |
| guard تست برای DB تست پورت 5434 | ✅ تأیید شد |

---

*پایان گزارش وضعیت.*