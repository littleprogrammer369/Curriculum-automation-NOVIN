# مدل داده و گردش کار

**نسخه:** 1.0.0  
**تاریخ:** 2026-11-11

---

## جدول‌ها

| جدول | توضیح |
|-------|-------|
| organizations | سازمان/tenant |
| users | کاربران |
| memberships | نقش کاربر در سازمان |
| refresh_sessions | توکن‌های refresh (SHA-256 hash) |
| audit_events | گزارش کار امنیتی |
| units | واحدهای آموزشی |
| planning_cycles | چرخه برنامه‌ریزی |
| cycle_units | عضویت واحد در چرخه |
| resources | منابع (rooms, instructors) |
| resource_availability | پنجره دسترسی |
| cohorts | گروه‌های دانشجویی |
| course_offerings | ارائه دوره |
| offering_units | واحدهای دخیل در ارائه |
| offering_cohorts | گروه‌های هدف |
| meeting_requirements | الزامات جلسه |
| submissions | درخواست رسمی واحد |
| shared_offering_approvals | تأيید دستگاه مشترك |
| solver_runs | اجرای حل‌كننده |
| solver_assignments | زمان‌بندی محضوف |
| schedule_publications | تاريخچه انتشار |

---

## گردش كار

1. ايجاد چرخه -> 2. افزودن واحد -> 3. منابع -> 4. دسترسي -> 5. ارائه
-> 6. تاييد مشترك -> 7. ارسال -> 8. preflight -> 9. Solver
-> 10. Publish -> 11. Export

---

*پایان.*
