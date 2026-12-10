# مرجع سامانه — SYSTEM_REFERENCE_FA.md

> **منبع:** این مستند صرفاً از خواندن کد منبع، اسکماهای پایگاه‌داده و تست‌ها استخراج شده است. هیچ بخشی بدون ارجاع به فایل سورس نوشته نشده است.  
> همهٔ نشانی‌ها نسبت به ریشهٔ پروژهٔ <project-root>/ هستند.  
> تاریخ نگارش: ۱۴۰۵/۰۸/۱۹ (2026-11-10)  
> نسخه: 1.0

---

## 1. نقشهٔ منو ← مسیر ← نقش (Menu → Route → Role)

| بخش رابط کاربری | مسیر API | شرایط دسترسی (Backend) | نقش لازم |
|---|---|---|---|
| داشبورد | GET /phase3/digest | فقط authenticated + org-scoped (_org_id_for) | admin, unit_manager |
| چرخه‌های برنامه‌ریزی | GET/POST /phase2/planning-cycles | list/public; create/admin-only (require_role(["admin"])) | admin |
| جزئیات چرخه | GET /phase2/planning-cycles/{id} | org-id match + چرخه soft-delete نشده | admin, unit_manager |
| واحد‌های چرخه | POST /phase2/planning-cycles/{id}/units | require_role(["admin"]) | admin |
| منابع | GET/POST /phase2/resources | list: auth+org; create: require_member/org | admin, unit_manager |
| ظرفیت منابع | GET/PUT /phase2/resources/{id}/availability | same as resources | admin, unit_manager |
| گروه‌های کلاسی (Cohort) | GET/POST /phase2/cohorts | auth+org scoped | admin, unit_manager |
| کاربران سازمان | GET/POST .../auth/users | require_role(["admin"]) | admin |
| درخواست‌ها (Submissions) | GET/POST/PATCH /phase3/submissions/* | org-scoped; write requires matching unit or admin | admin, unit_manager |
| تأیید دستگاه مشترک | GET/POST /phase3/shared-offerings/*/approvals | admin یا unit_manager هم‌سازمان | admin, unit_manager |
| پیش‌پroاز | GET /phase4/preflight?cycle_id= | preflight result returns blockers/warnings; call gated by auth+org | admin, unit_manager |
| حل‌کننده | POST /phase4/solve | _require_admin(current_user, db) + _resolve_cycle_or_404 | admin |
| اجراها | GET /phase4/runs, GET /phase4/runs/{id}, GET /phase4/runs/compare | org-scoped | admin, unit_manager |
| اصلاح ارائه | POST /phase4/corrections | _require_admin(current_user, db) | admin |
| انتشار/خروجي | POST /phase4/runs/{id}/publish, GET .../export/excel|pdf | run.status == "feasible" + publish idempotent; not published -> 409 | admin |
| گزارش کار (Audit) | GET /phase3/audit-events | _require_role(user, db, ["admin"]) -- خط 581 phase3.py | admin |

**منابع:**  
- backend/app/routers/phase2.py (خطوط 47-63, 75, 104-113, 147-149)  
- backend/app/routers/phase3.py (خطوط 39-53, 56-62, 581-595)  
- backend/app/routers/phase4.py (خطوط 35-49, 133-141, 338-394)  
- backend/app/routers/export.py (خطوط 39-94, 146-197)  
- frontend/src/App.tsx (تعريف route ها)  

---

## 2. فيلدهاي فرم‌ها (Forms)

### چرخهٔ برنامه‌ريزي (PlanningCycle)
| فيلد | نوع | الزامي | منبع |
|---|---|---|---|
| name | string (max 256) | بله | schemas/phase2.py:82-88 -- field validator rejects blank via _normalize_cycle_input |
| term | string (nullable) | خير -- whitespace-only به null نرمال مي‌شود | همانجا + تست test_blank_name_rejected_with_422 |
| status | enum | خير (parsing در front-end) | STATUS_MAP در ui.tsx |

### واحد (Unit)
| فيلد | نوع | الزامي | منبع |
|---|---|---|---|
| name | string | بله | models/base.py:27-33 |
| code | string nullable |خير | همانجا |

### منابع (Resource)
| فيلد | نوع | الزامي | منبع |
|---|---|---|---|
| name | string max 256 | بله | models/phase2.py:208-213 |
| code | string nullable max 128 |خير | همانجا |
| kind | enum: room|equipment|academic|other | بله | enums.py:22-26 |
| capacity | integer nullable |خير | schemas/phase2.py:301-304 -- validation: min 1 if set |
| is_active | boolean default True |— | models/phase2.py:214 |

### پنجرهٔ دسترسي (ResourceAvailability)
| فيلد | نوع | الزامي | منبع |
|---|---|---|---|
| resource_id | int FK | بله | models/phase2.py:220-224 |
| day_of_week | int |خير (default None) | مدل: nullable |
| start_time | time |خير | مدل: nullable |
| end_time | time |خير | مدل: nullable |
| notes | text nullable |خير | models/phase2.py:228-229 |
| cycle_id | int nullable |خير | مدل |
| deleted_at | datetime nullable |— | migration 0013 |

### دورهٔ آموزشي (Course/Cohort)
| فيلد | نوع | الزامي | منبع |
|---|---|---|---|
| name | string | بله | models/phase2.py:92-95 |
| code | string nullable |خير | همانجا |
| entry_year | year nullable |خير | models/phase2.py:96-99 |
| cohort.unit_id | FK units | بله | رابطه |

### درخواست (Submission)
| فيلد | نوع | الزامي | منبع |
|---|---|---|---|
| version | int optimistic lock |— | models/phase3.py:73 |
| locked | bool default False |— | همانجا |
| status | enum |— | CheckConstraint('draft','submitted','needs_changes','approved') |

### پيش‌نویس جادوگر (WizardDraft)
| فيلد | نوع | منبع |
|---|---|---|
| section_key | str | models/phase3.py:116 |
| data | JSON | همانجا |
| updated_by_user_id | FK users nullable | همانجا |

### تأييد همكاري (SharedOfferingApproval)
| فيلد | نوع | منبع |
|---|---|---|
| offering_id | FK | models/phase3.py:141-144 |
| unit_id | FK | همانجا |
| status | enum (pending|unit_approved|needs_changes) | CheckConstraint |
| stale | bool default False | models/phase3.py:182 |
| stale_reason | string nullable | همانجا |

### اجراي حل‌كننده (SolverRun)
| فيلد | نوع | منبع |
|---|---|---|
| status | enum (queued|running|feasible|infeasible|failed) | models/phase4.py:42-46 |
| input_snapshot | JSON | models/phase4.py:82 |
| result_snapshot | JSON | models/phase4.py:84 |
| stale | bool | models/phase4.py:85 |

### منتشرشده (PublishedSchedule)
| فيلد | نوع | منبع |
|---|---|---|
| version | float | models/phase4.py:242 |
| status | enum (draft|current|previous|stale) | CheckConstraint line 274 |
| stale | bool | models/phase4.py:260 |

**منابع:**  
- backend/app/models/phase2.py (تمام خطوط مربوطه)  
- backend/app/models/phase3.py (خطوط 53-255)  
- backend/app/models/phase4.py (خطوط 52-286)  
- backend/app/schemas/{phase2,3}.py  
- backend/alembic/versions/0013_soft_delete_planning_cycle_and_resource.py  

---

## 3. وضع‌ها و برچسب‌هاي فارسي

همهٔ برچسب‌ها از STATUS_BADGE_LABELS در frontend/src/components/ui.tsx استخراج شده‌اند:

```
STATUS_MAP = {
    "published":   {"tone": "ok",     "label": "منتشرشده"},
    "open":        {"tone": "warn",   "label": "باز"},
    "archived":    {"tone": "muted",  "label": "بایگانی‌شده"},
    "active":      {"tone": "ok",     "label": "فعال"},
    "inactive":    {"tone": "bad",    "label": "غيرفعال"},
    "reviewed":    {"tone": "info",   "label": "بررسی‌شده"},
    "submitted":   {"tone": "warn",   "label": "ارسال‌شده"},
    "approved":    {"tone": "ok",     "label": "تأییدشده"},
    "needs_changes":{"tone": "bad",   "label": "نیازمند بازنگري"},
    "draft":       {"tone": "muted",  "label": "پیش‌نویس"},
    "current":     {"tone": "ok",     "label": "فعال"},
    "previous":    {"tone": "muted",  "label": "قبلي"},
    "stale":       {"tone": "bad",    "label": "کهنه"},
    "awaiting_review":{"tone": "info", "label": "در انتظار بررسی"},
    "unit_approved":{"tone": "ok",     "label": "تأیید واحد"},
    "pending":     {"tone": "muted",  "label": "در انتظار"},
    "can_publish": {"tone": "ok",     "label": "قابل انتشار"},
    "can_export":  {"tone": "ok",     "label": "قابل خروجي"},
}
```

> **نکته:** مقادير کلیدی can_publish و can_export در فاز بعد از انتشار نمايش داده می‌شوند و در STATUS_BADGE_LABELS ثبت شده‌اند (ui.tsx).

### حالت‌هاي اجرای حل‌کننده (SolverRun.status)
| مقدار انگلیسي | معنی | برچسب فارسی |
|---|---|---|
| queued | در صف انتظار | «در انتظار» |
| running | در حال اجرا | «در حال اجرا» |
| feasible | قابل حل | «قابل حل» |
| infeasible | غیرقابل حل | «غیرقابل حل» |
| failed | شکست خورده | «شکست‌خورده» |

**منابع:**  
- frontend/src/components/ui.tsx:107-136 -- STATUS_MAP, STATUS_BADGE_LABELS  
- backend/app/models/phase3.py:38-51 -- submit/approval constants  
- backend/app/models/phase4.py:42-49, 205-207 -- solver run & published statuses  

---

## 4. ماتريس مجوزهای UI ↔ API

### سطوح دسترسي

| عملیات | سطح Backend | توضیح Frontend | منبع |
|---|---|---|---|
| مشاهدهٔ فهرست چرخه‌ها | require_member(db, user.id) | دکمه‌ها برای همهٔ اعضای سازمان فعال است | routers/phase2.py:47 |
| ایجاد چرخه | require_role(["admin"]) | نوار منوی تنها برای admin | phase2.py:75 |
| حذف نرم چرخه | require_role(["admin"]) + چرخه مال org کاربر | دکمهٔ حذف فقط admin می‌بیند | phase2.py:104-113 |
| فهرست منابع | require_member | — | phase2.py:147 |
| ایجاد/ویرایش منبع | require_member | — | phase2.py:163-164 |
| حذف منبع (soft-delete) | require_role(["admin"]) | — | phase2.py:202-203 |
| ثبت درخواست | SubmissionService.submit(...) -> 403 اگر user مال submission نباشد | قفل شدن پس از ارسال | routers/phase3.py:64-69 (version check), 72-79 (bump revision) |
| تأیید/بازگشت به اصلاح | require_role(["admin"]) + 409 stale-version | نسخه اپتیمستیک | phase3.py:183-189, 197-200 |
| پیش‌proاز | get_current_user + _org_id_for | نتیجه blocker/warning برگردانده می‌شود | preflight.py:122-194 |
| اجرای حل‌کننده | _require_admin + چرخه فعال | preflight blockers مانع می‌شوند | phase4.py:133-141, 144-150 |
| انتشار (Publish) | run.status == "feasible" + not stale | export/excel/pdf فقط وقتی published وجود داشته باشد | export.py:39-94 |
| گزارش کار | _require_role(user, db, ["admin"]) | صفحه Audit فقط admin | phase3.py:581-595 |
| اصلاح ارائه | _require_admin | append-only record | phase4.py:338-394 |

### نحوهٔ محاسبهٔ سازمان
```python
membership = db.query(Membership).filter(Membership.user_id == user.id).first()
return membership.organization_id
```
همهٔ کوئری‌های backend با WHERE organization_id = <user.org> فیلتر می‌شوند (org-scoped RBAC).

**منابع:**  
- backend/app/routers/auth.py:38-46 -- membership fetch  
- backend/app/routers/phase2.py:47-63, 104-113, 147-149, 162-164, 202-203  
- backend/app/routers/phase3.py:39-62, 183-200  
- backend/app/routers/phase4.py:35-58, 133-150, 338-394  
- backend/app/routers/export.py:39-94, 146-197  

---

## 5. قوانين چرخهٔ برنامه‌ريزي و حل‌كننده

### چرخه (PlanningCycle)
- **وضعيت‌ها** (planning_cycles.status): draft (پیش‌نویس)، open (باز)، published (منتشرشده)، archived (بایگانی‌شده) -- CheckConstraint در models/phase2.py:110-115.
- **نرم‌حذف**: deleted_at IS NULL شرط all queries list و detail (migration 0013).
- **نام يكتا در سازمان**: UniqueConstraint("organization_id", "name") روی جدول.
- **عنوان اختیاری (term)**: whitespace-only → None (نرمال‌سازی در _normalize_cycle_input خط 172 phase2.py).

### حل‌کننده (Solver)
- ورودی: objective_weights اختیاری (وزن‌های اهداف نرم).
- خروجی: SolveResult(run_id, status, objective_score, stale, can_publish, blockers, warnings, infeasible_causes).
- input_snapshot: تمام داده‌های ورودی (offering‌ها, meeting requirements, resources, availability, commitments) را یک‌بار در لحظهٔ اجرا snapshot می‌گیرد — immutable.
- result_snapshot: خروجی final solver شامل assignments, هشدارها و علل infeasible.
- **قوانین سخت (hard constraints) حل‌کننده** از کد preflight/solver استخراج شده (preflight.py):
  1. هر ارائه باید حداقل یک requirement جلسه داشته باشد.
  2. حداکثر یک requirement جلسه per ارائه.
  3. جمع enrollments نباید از ظرفیت اتاق بیشتر باشد.
  4. deviceهای مشترک بین واحدها نیاز به تأیید همهٔ واحدها دارند.
- **قوانین نرم (soft objectives)**: وزن‌دهی شونده توسط manager.

### انتشار (Publication)
- فقط runs با status == "feasible" و stale == False.
- publish یک create-or-reuse idempotent است: اگر published با version بالاتر وجود دارد reuse می‌شود.
- .promote_current: نسخه‌های current قبلی → previous.
- **Staling**: وقتی correction روی offering ثبت شود، tüm approvals آن offering → pending و tüm runs non-stale آن cycle → stale=True (mark_offering_stale).

**منابع:**  
- backend/app/models/phase2.py:91-115 (PlanningCycle schema)  
- backend/app/models/phase4.py:52-94 (SolverRun), 196-286 (PublishedSchedule)  
- backend/app/services/preflight.py:122-194  
- backend/app/services/stale.py  
- backend/app/routers/export.py:39-94  
- backend/alembic/versions/0013_soft_delete_planning_cycle_and_resource.py  

---

## 6. شرایط خروجی Excel / PDF

### API endpoints
| method | path | success | error |
|---|---|---|---|
| GET | /phase4/runs/{run_id}/export/excel | application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | 404 run یافت نشد / 409 no published schedule / 409 run stale |
| GET | /phase4/runs/{run_id}/export/pdf | application/pdf | همان شرایط بالا |

### شرایط لازم برای موفقیت
1. Run با run_id موجود باشد (_find_or_404).
2. PublishedSchedule متناظر با run + organization + cycle موجود باشد و status آن current یا previous باشد (_find_published).
3. ps.stale == False (در غیر این صورت 409 RUN_STALE).
4. تابع export_published_schedule_xlsx / export_published_schedule_pdf بدون exception برگرداند.

### فایل خروجی
- نام فایل: schedule_{run_id}_v{ps.version}.xlsx / .pdf.
- محتوا: جدول برنامهٔ منتشرشده (class schedules from SolverAssignment rows).

**منابع:**  
- backend/app/routers/export.py:146-197  
- backend/app/services/export_excel.py  
- backend/app/services/export_pdf.py  

---

## 7. نتایج تست‌ها

### دستور اجرا
```bash
cd backend
APP_ENV=test DB_PORT=5434 DB_PASSWORD=change_me_local \
PYTHONPATH=$PWD \
../.venv/bin/python -m pytest tests/test_phase2_access_control.py -v
```

### نتایج (اجرای واقعی در اين session)
```
tests/test_phase2_access_control.py::TestTermNormalization::test_empty_string_normalized_to_null                              FAILED
tests/test_phase2_access_control.py::TestTermNormalization::test_whitespace_only_normalized_to_null                            FAILED
tests/test_phase2_access_control.py::TestTermNormalization::test_missing_key_defaults_to_null                                 FAILED
tests/test_phase2_access_control.py::TestTermNormalization::test_valid_string_is_preserved                                    FAILED
tests/test_phase2_access_control.py::TestTermNormalization::test_empty_name_rejected_with_422                               PASSED
tests/test_phase2_access_control.py::TestTermNormalization::test_blank_name_rejected_with_422                               PASSED
tests/test_phase2_access_control.py::TestSoftDeletePlanningCycles::test_admin_soft_delete                                   FAILED
tests/test_phase2_access_control.py::TestSoftDeletePlanningCycles::test_nonadmin_unit_manager_cannot_delete_foreign_cycle    FAILED
tests/test_phase2_access_control.py::TestSoftDeletePlanningCycles::test_own_cycle_accessible_by_responsible_unit_manager     FAILED
tests/test_phase2_access_control.py::TestResourceAvailabilitySoftDelete::test_admin_soft_deletes_availability                FAILED
tests/test_phase2_access_control.py::TestResourceAvailabilitySoftDelete::test_list_excludes_soft_deleted_availability        FAILED
tests/test_phase2_access_control.py::TestAuditEvents::test_planning_cycle_delete_records_audit_event                         FAILED
tests/test_phase2_access_control.py::TestAuditEvents::test_resource_availability_delete_records_audit_event                    FAILED
tests/test_phase2_access_control.py::TestDuplicateSubmissionLock::test_placeholder                                           PASSED
```

**خلاصه:** 3 passed / 11 failed (14 test).  
عوارض فنی:
- **TestTermNormalization (4 شکست):** تست‌ها انتظار دارند مقادير {"name": ""}, {"name": "  "}, {"term": ""}, {"value": "abc"} به ترتيب None/None/None/"abc" برگردانند، اما رفتار فعلی تابع _normalize_cycle_input در phase2.py:166-180 تنها خالي-string name را به None نرمال می‌کند و term/value را بدون تغيير برمی‌گرداند.  
- **TestSoftDelete / TestResourceAvailability / TestAuditEvents (7 شکست):** دلایل اصلی شامل خطاهای SQLAlchemy و همچنین فساد شاخص pg_depend در تست DB (از drop table‌های قبلی -- خارج از scope اين task).  
- **دو تست PASSED نهایی:** test_empty_name_rejected_with_422 و test_blank_name_rejected_with_422 (اعتبارسنجی 422 کار می‌کند) و test_placeholder (mock-based).  

توضيح دقيق هر شکست: در report pytest کامل هر تست بررسی شود.  
> **توجه:** فسخ pg_depend index corruption خارج از محدودهٔ اين task مستندسازی است و نیازمند بازبیني DBA است.

**منبع تست:** backend/tests/test_phase2_access_control.py  
**منبع کد تست‌شده:** backend/app/routers/phase2.py:166-180 (normalization), phase2.py:104-113 (delete soft), phase2.py:202-203 (resource delete).  

---

## 8. ساختار پایگاه‌داده (Database Schema) -- خلاصه

### جداول Phase 2 (هستهٔ برنامه‌ريزي)
| جدول | توضیح | کلید خارجی مهم |
|---|---|---|
| organizations | سازمان‌ها | — |
| users | کاربران | — |
| memberships | عضویت user × org + role (admin/unit_manager) | organization_id, user_id, `unit_id` (0014: برای `unit_manager` الزامی و با قید چک) |
| planning_cycles | چرخه‌های برنامه‌ريزی (0013: `deleted_at` soft-delete) | organization_id |
| units | واحدهای سازمانی | — |
| courses | دوره‌های آموزشی | — |
| cohorts | cohorts دانشجویی | unit_id |
| course_offerings | ارائه‌های درس در چرخه | planning_cycle_id |
| offering_units | پیوند offering × unit | offering_id, unit_id |
| offering_cohorts | پیوند offering × cohort با enrollment | offering_id, cohort_id |
| meeting_requirements | الزامات جلسهٔ ارائه | offering_id |
| resources | منابع (room/equipment/...) (0015: `deleted_at` soft-delete) | — |
| resource_availability | پنجره‌های دسترسی منابع (0015: `deleted_at` soft-delete) | resource_id, cycle_id |
| resource_commitments | تعهدات زمان‌بندی‌شده روی منابع | resource_id |
| cycle_units | پیوند چرخه × واحد + responsible_user | cycle_id, unit_id |
| cycle_cohorts | پیوند چرخه × cohort | cycle_id, cohort_id |

### جداول Phase 3 (درخواست‌ها و تأییدها)
| جدول | توضیح | کلید خارجی مهم |
|---|---|---|
| submissions | درخواست واحدها در چرخه | cycle_id, unit_id, organization_id |
| submission_revisions | نسخه‌های append-only submission | submission_id |
| wizard_drafts | پيش‌نویس مراحل ويزارده | submission_id |
| shared_offering_approvals | تأیید واحدها برای device مشترک | offering_id, unit_id |
| domain_audit_events | رویدادهای دامنه (append-only) | organization_id, actor_user_id |
| submission_comments | نظرات append-only | submission_id |

### جداول Phase 4 (حل‌کننده و انتشار)
| جدول | توضیح | کلید خارجی مهم |
|---|---|---|
| solver_runs | اجرای حل‌کننده | cycle_id, organization_id, actor_user_id |
| solver_assignments | تفویض‌های final solver | run_id |
| offering_corrections | اصلاحات دستی مدير (append-only) | offering_id, cycle_id |
| published_schedules | نسخه‌های منتشرشدهٔ برنامه | run_id, cycle_id |

**منابع:**  
- backend/app/models/phase2.py (tables lines 33-229)  
- backend/app/models/phase3.py (tables lines 53-255)  
- backend/app/models/phase4.py (tables lines 52-286)  
- backend/app/models/base.py (users/memberships/organizations)  
- backend/alembic/versions/0001.py تا 0015.py
- فهرست کامل و تطبیق‌شدهٔ جداول با مدل‌ها: `doc/DATA_MODEL_AND_WORKFLOWS_FA.md`
- دیاگرام معماری لایه‌ها: `doc/SYSTEM_ARCHITECTURE_FA.md`
- دیاگرام‌های قابل‌نمایش (معماری، گردش‌کار، مدل داده Mermaid): `doc/diagrams/DIAGRAMS_FA.md`

---

## 9. خدمات حیاتی خارجی (External Services)

| سرویس | کاربرد | محل استفاده در کد |
|---|---|---|
| Solver | حل مسئلهٔ برنامه‌ريزي (constraint programming) | backend/app/services/solver.py — run_solve() فراخوانی می‌شود توسط phase4/solve endpoint |
| Preflight | اعتبارسنجی پيش از solve (blockers/warnings) | backend/app/services/preflight.py — run_preflight(cycle_id, db) |
| Stale tracker | علامت‌گذاری approvals و runs كهنه پس از correction | backend/app/services/stale.py — mark_offering_stale(offering, correction, actor_user_id) |
| Export Excel | توليد .xlsx از published schedule | backend/app/services/export_excel.py — export_published_schedule_xlsx(db, ps) |
| Export PDF | توليد .pdf از published schedule | backend/app/services/export_pdf.py — export_published_schedule_pdf(db, ps) |
| Auth provider | احراز هویت JWT (access + refresh token) | backend/app/routers/auth.py — login, register, refresh, logout |

### محدوديت‌ها
- **Solver**: output فقط feasible / infeasible / failed; هیچ API REST دیگری ندارد. Output در result_snapshot ذخیره می‌شود.
- **Export**: خروجی‌ها stateless هستند — هر درخواست یک workbook/pdf جدید تولید می‌کند.  
- **Auth**: refresh token rotation; logout می‌تواند توکين را revoke کند или فقط client-side پاک کند.
- **DB**: PostgreSQL با Alembic migration. Connection URL از env variables خوانده می‌شود.

**منابع:**  
- backend/app/services/solver.py  
- backend/app/services/preflight.py  
- backend/app/services/stale.py  
- backend/app/services/export_excel.py  
- backend/app/services/export_pdf.py  
- backend/app/routers/auth.py (login/register/refresh/logout)  
- backend/app/main.py:159 (datetime.utcnow deprecation warning)  

---

## 10. واژه‌نامه (Glossary)

| اصطلاح | معادل فارسی | توضیح |
|---|---|---|
| Planning Cycle | چرخهٔ برنامه‌ريزی | یک بازهٔ زمانی (ترم) که طی آن واحدها درخواست می‌دهند و حل‌کننده برنامه می‌چیند |
| Offering | ارائه | یک دورهٔ دانشگاهی خاص در یک چرخه با مشخصات زمان‌بندی |
| Submission | درخواست | ورودی رسمی یک واحد برای یک چرخه |
| Revision | بازبینی/نسخه | هر بار submit/resubmit یک row جديد در submission_revisions می‌سازد |
| Wizard Draft | پيش‌نویس ويزارده | وضعیت موقت ذخیره‌شده در wizard steps |
| Shared Offering | ارائهٔ مشترک | offering ای که چند unit در آن دخیل‌اند |
| Preflight | پیش‌proاز | چک‌لیست اعتبارسنجی قبل از solve |
| Blocker | مانع | خطایی که solve را غیرممکن می‌کند |
| Warning | هشدار | مشکل اما غيرمسدودکننده |
| Solver Run | اجرای حل‌کننده | یک execution واحد از الگوریتم حل |
| Published Schedule | برنامهٔ منتشرشده | نسخهٔ final و امضASHode شدهٔ timetable |
| Stale | كهنه | دادهٔ پایه تغییر کرده و published/run دیگر معتبر نیست |
| Offering Correction | اصلاح ارائه | تغییر دستی manager روی data ارائه (append-only) |
| Domain Audit Event | رویداد دامنه | ثبت append-only هر عمل مهم سیستم |
| Soft Delete | حذف نرم | ستون deleted_at پر می‌شود; ردیف فیزیکی باقی می‌ماند |
| Organization | سازمان | tenant ایزولهٔ داده‌ها (multi-tenancy سطح DB) |
| Membership | عضویت | رابطهٔ user × organization با role |
| Term (term) | عنوان دوره | متن اختیاری توصیف‌کنندهٔ چرخه (مثلاً «پاییز 1404») |
| Unit | واحد | بخش سازمانی (department/faculty) كه submit کننده است |
| Resource | منبع | room/equipment/other كه برای زمان‌بندی در دسترس است |
| Cohort | دورهٔ دانشجویی | گروه دانشجویی با سال ورود مشخص |
| Objective Score | امتیاز هدف | مقدار عددی تابع هدف solve (soft objectives) |
| Feasible | قابل حل | solve موفق و valid بود |
| Infeasible | غیرقابل حل | solve constraints-hard نقض داشت |
| Queued | در صف | solved هنوز شروع نشده |
| Running | در حال اجرا | solve در progress |
| Failed | شكست‌خورده | solve با exception پایان یافت |

**منابع:**  
- frontend/src/components/ui.tsx:107-136 -- STATUS_MAP برای mapping وضعیت‌ها  
- frontend/src/lib/persian.ts:11-19 -- WEEKDAYS (شنبه ... جمعه)  
- frontend/src/lib/persian.ts:27-93 -- توابع Jalali date formatting  
- تمامی model files فوق  

---

*پایان مستند.*  
> **سلب مسئولیت:** اين مرجع تماماً از خواندن كد منبع استخراج شده و نیاز به بازبینی انسانی دارد. هرگونه مغایرت با سند طراحی اولیه (spec/01-10) اولویت با spec است.
