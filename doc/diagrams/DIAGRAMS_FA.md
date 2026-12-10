# دیاگرام‌های تحویل‌شده — DIAGRAMS_FA.md

**تاریخ:** 2026-12-10

> دیاگرام‌ها به‌صورت Mermaid هستند و با رندررِ Mermaid (مثلاً GitHub) قابل‌نمایش‌اند.
> سورس رسمی هر دیاگرام در فایل `.mmd` هم‌پوشه نگهداری می‌شود (هر دو در `MANIFEST.sha256` ثبت‌اند).

**پیوند اسناد مرتبط:**
- معماری لایه‌ای: `doc/SYSTEM_ARCHITECTURE_FA.md`
- مدل داده و گردش‌کار: `doc/DATA_MODEL_AND_WORKFLOWS_FA.md`
- مرجع اسکیمای DB: `doc/SYSTEM_REFERENCE_FA.md` (بخش ۸)

---

## ۱) معماری سامانه

(سورس: `doc/diagrams/architecture.mmd`)

```mermaid
flowchart TB
  subgraph Client
    FE["Frontend React 18 + Vite<br/>(base: /barnamehsaz/, BrowserRouter basename)"]
  end
  FE -- "HTTP REST JSON<br/>/api/v1 (same-origin)" --> GW
  subgraph Backend["Backend FastAPI (Python)"]
    GW["routers: auth / phase2 / phase3 / phase4 / export"]
    SVC["services: preflight, solver (OR-Tools CP-SAT), stale, export xlsx/pdf"]
    ORM["SQLAlchemy ORM<br/>models: base, phase2, phase3, phase4"]
    CORE["core: rbac, jwt_utils, password_utils, cors, config"]
  end
  GW --> SVC
  GW --> ORM
  GW --> CORE
  ORM -- "TCP 5433 (dev)" --> PG[(PostgreSQL 16<br/>barnamehsaz_novin_dev)]
  NOTE["auth: Bearer JWT (in-memory),<br/>CORS same-origin, credentials=false"]:::note
  classDef note fill:#f5f5f5,stroke:#999,stroke-dasharray:4 4
```

---

## ۲) گردش‌کار برنامه‌ریزی

(سورس: `doc/diagrams/workflow.mmd`)

```mermaid
flowchart LR
  A["1. ایجاد چرخه<br/>planning_cycles"] --> B["2. اتصال واحد‌ها + مسئول<br/>cycle_units"]
  B --> C["3. منابع / اتاق و استاد<br/>resources"]
  C --> D["4. پنجرهٔ دسترسی<br/>resource_availability"]
  D --> E["5. ارائه‌های درس<br/>course_offerings + offering_units/cohorts + meeting_requirements"]
  E --> F["6. تأیید دستگاه مشترک<br/>shared_offering_approvals (همهٔ واحد‌های دخیل)"]
  F --> G["7. ارسال درخواست (ویزارد + پیش‌نویس)<br/>submissions"]
  G --> H{"8. Preflight<br/>موانع/قوانین سخت"}
  H -- "موجود" --> G
  H -- "آزاد" --> I["9. Solver (CP-SAT) → feasible/infeasible<br/>solver_runs + solver_assignments"]
  I --> J["10. Publish نسخه‌بندی‌شده<br/>published_schedules"]
  J --> K["11. Export xlsx/pdf"]
  L["اصلاح دستی (offering_corrections) → staling اجرای‌های منتشرشده"]:::note
  L -.-> I
  classDef note fill:#fff3e0,stroke:#e65100,stroke-dasharray:4 4
```

---

## ۳) مدل داده (ER)

(سورس: `doc/diagrams/data-model.mmd`)

```mermaid
erDiagram
  ORGANIZATIONS ||--o{ USERS : "عضویت"
  ORGANIZATIONS ||--o{ MEMBERSHIPS : "عضویت"
  USERS ||--o{ MEMBERSHIPS : "نقش (admin/unit_manager)"
  MEMBERSHIPS }o--|| UNITS : "unit_id (0014: فقط unit_manager)"
  ORGANIZATIONS ||--o{ PLANNING_CYCLES : "چرخه" 
  ORGANIZATIONS ||--o{ UNITS : "واحد آموزشی"
  ORGANIZATIONS ||--o{ RESOURCES : "منبع"
  PLANNING_CYCLES ||--o{ CYCLE_UNITS : "واحد در چرخه + مسئول"
  UNITS ||--o{ CYCLE_UNITS : ""
  PLANNING_CYCLES ||--o{ COURSE_OFFERINGS : ""
  COURSE_OFFERINGS ||--o{ OFFERING_UNITS : "واحد دخیل"
  UNITS ||--o{ OFFERING_UNITS : ""
  COURSE_OFFERINGS ||--o{ OFFERING_COHORTS : ""
  COHORTS ||--o{ OFFERING_COHORTS : ""
  COURSE_OFFERINGS ||--o{ MEETING_REQUIREMENTS : ""
  RESOURCES ||--o{ RESOURCE_AVAILABILITY : "پنجرهٔ دسترسی"
  PLANNING_CYCLES ||--o{ RESOURCE_AVAILABILITY : ""
  RESOURCES ||--o{ RESOURCE_COMMITMENTS : ""
  COURSE_OFFERINGS ||--o{ SUBMISSIONS : "درخواست واحد"
  UNITS ||--o{ SUBMISSIONS : ""
  SUBMISSIONS ||--o{ SUBMISSION_REVISIONS : "append-only"
  SUBMISSIONS ||--o{ WIZARD_DRAFTS : "پیش‌نویس"
  SUBMISSIONS ||--o{ SUBMISSION_COMMENTS : ""
  COURSE_OFFERINGS ||--o{ SHARED_OFFERING_APPROVALS : "تأیید مشترک"
  UNITS ||--o{ SHARED_OFFERING_APPROVALS : ""
  PLANNING_CYCLES ||--o{ SOLVER_RUNS : "اجرا"
  SOLVER_RUNS ||--o{ SOLVER_ASSIGNMENTS : "تخصیص نهایی"
  SOLVER_RUNS ||--o{ PUBLISHED_SCHEDULES : "انتشار نسخه‌بندی‌شده"
  COURSE_OFFERINGS ||--o{ OFFERING_CORRECTIONS : "اصلاح (staling)"
  USERS ||--o{ REFRESH_SESSIONS : "refresh token (SHA-256)"
  ORGANIZATIONS ||--o{ DOMAIN_AUDIT_EVENTS : "رویداد دامنه"
  USERS ||--o{ DOMAIN_AUDIT_EVENTS : "actor"
```

---

*پایان.*
