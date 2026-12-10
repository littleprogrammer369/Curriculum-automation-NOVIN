# مدل داده و گردش کار

**نسخه:** 1.1.0
**تاریخ:** 2026-12-10 (به‌روزرسانی فهرست جداول با مدل‌های فعلی تا migration 0015)

**پیوند اسناد مرتبط:**
- دیاگرام معماری و گردش‌کار کلی: `doc/SYSTEM_ARCHITECTURE_FA.md`
- مرجع کامل اسکیمای DB: `doc/SYSTEM_REFERENCE_FA.md` (بخش ۸)
- دیاگرام‌های قابل‌نمایش (Mermaid): `doc/diagrams/DIAGRAMS_FA.md` (data-model.mmd + workflow.mmd)

---

## جدول‌ها

| جدول | توضیح |
|-------|-------|
| organizations | سازمان/tenant |
| users | کاربران |
| memberships | نقش کاربر در سازمان (0014: `unit_manager` به `unit_id` واقعی متصل است) |
| refresh_sessions | توکن‌های refresh (SHA-256 hash) |
| audit_events | گزارش کار امنیتی |
| units | واحدهای آموزشی |
| planning_cycles | چرخه برنامه‌ریزی (0013: `deleted_at` soft-delete) |
| cycle_units | عضویت واحد در چرخه + responsible_user |
| resources | منابع (rooms, instructors) (0015: `deleted_at` soft-delete) |
| resource_availability | پنجره دسترسی (0015: `deleted_at` soft-delete) |
| resource_commitments | تعهدات زمان‌بندی‌شده روی منابع |
| cohorts | گروه‌های دانشجویی |
| courses | دوره‌های آموزشی |
| course_offerings | ارائه دوره در چرخه |
| offering_units | واحدهای دخیل در ارائه |
| offering_cohorts | گروه‌های هدف |
| meeting_requirements | الزامات جلسه |
| cycle_cohorts | پیوند چرخه × cohort |
| submissions | درخواست رسمی واحد |
| submission_revisions | نسخه‌های append-only درخواست |
| submission_comments | نظرات append-only |
| wizard_drafts | پیش‌نویس مراحل ویزارد |
| shared_offering_approvals | تأیید دستگاه مشترک |
| domain_audit_events | رویدادهای دامنه (append-only) |
| solver_runs | اجرای حل‌کننده |
| solver_assignments | تخصیص‌های نهایی حل‌کننده |
| offering_corrections | اصلاحات دستی (append-only) |
| published_schedules | تاریخچه انتشار (نام صحیح جدول؛ پیش‌تر schedule_publications) |
| alembic_version | نسخه migration (مدیریت‌شده توسط Alembic) |

> تطبیق با مدل‌ها: فهرست بالا دقیقاً با `__tablename__`های `backend/app/models/` (base، phase2، phase3، phase4) و خروجی `alembic upgrade head` (29 جدول public شامل `alembic_version`) هم‌خوانی دارد.

---

## گردش كار

1. ايجاد چرخه -> 2. افزودن واحد -> 3. منابع -> 4. دسترسي -> 5. ارائه
-> 6. تاييد مشترك -> 7. ارسال -> 8. preflight -> 9. Solver
-> 10. Publish -> 11. Export

(دیاگرام معماری لایه‌ها: `SYSTEM_ARCHITECTURE_FA.md` بخش ۱)

---

*پایان.*
