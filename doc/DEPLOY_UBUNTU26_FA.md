# راهنمای استقرار و تست — Ubuntu 26.04 LTS + Docker Compose (VM تست)

**نسخه:** 1.0.1 (hotfix 10.2)
**وضعیت محصول:** «کاندیدای آمادهٔ تست» (test-ready) — **نه** تأییدشده برای production.
**منبع:** فقط بر پایهٔ سورس واقعی همین مخزن (backend FastAPI + frontend Vite + PostgreSQL 16). چیزِ حدسی نیست.

> **legacy:** راهنمای قدیمی `DEPLOY_UBUNTU24_APACHE_POSTGRES_FA.md` (Apache/systemd) **legacy** است؛ روشِ فعلیِ تست، این راهنما + `docker-compose.test.yml` است.

---

## ۱) معماری واقعی (از سورس)

| لایه | واقعیتِ سورس |
|---|---|
| Backend | FastAPI/uvicorn؛ پیشوند API = `/api/v1`؛ health = `GET /api/v1/health` (**liveness-only**، DB را نمی‌چکد) |
| Frontend | React + Vite؛ `base:'/barnamehsaz/'`؛ `VITE_API_BASE=/barnamehsaz/api/v1` در build **bake** می‌شود؛ proxy پیشوند SPA را strip می‌کند و بقیه را به backend می‌رساند |
| DB | PostgreSQL 16؛ `barnamehsaz_novin_test`؛ **تازه و خالی** (no seed)؛ volume نام‌دار `postgres_test_data`؛ **فقط داخلیِ شبکهٔ Compose** |
| Routing | `vite.proxy.ts` → `/barnamehsaz/api/...` با strip کردن `/barnamehsaz` → `http://backend:8000/api/v1/...` |

> **مهم:** `backend` هیچ پورت host ندارد؛ `4173` (vite preview) تنها پورتِ قابل‌دسترسی از host است. به API از طریق proxy (پورت 4173) وصل می‌شوید، نه 8000.

`docker-compose.test.yml` این توپولوژی را می‌سازد: `postgres` (خالی) + `backend` (uvicorn, `APP_ENV=ci` که seed را خاموش می‌کند) + `frontend` (vite preview با proxy).

---

## ۲) پیش‌نیازها

- Ubuntu 26.04 LTS (VM خالی)
- Docker Engine + Docker Compose (نصب رسمی از `docs.docker.com`)

نصب رسمی Docker:
```bash
# install docker engine + compose plugin (از docs.docker.com/engine/get-started/install) — فقط مستند؛ اجرا توسط تستر
```

Firewall (فقط پورت‌های لازم را باز کن؛ DB به host expose نمی‌شود):
```bash
sudo ufw allow 22/tcp    # ssh
sudo ufw allow 4173/tcp  # frontend (vite preview)؛ تنها پورتِ قابل‌دسترسی API + UI
# p5432 (DB) و p8000 (backend) به host expose نمی‌شوند؛ فقط درون شبکهٔ docker قابل دسترس‌اند.
```

---

## ۳) دریافت نسخه
```bash
git clone git@github.com:littleprogrammer369/Curriculum-automation-NOVIN.git
cd Curriculum-automation-NOVIN
# نسخهٔ مرجع این فاز: <HEAD> (به‌روز‌رسانی‌شده از origin/main)
```

---

## ۴) secret (بدون commit، بدون log)

مقادیر محرمانه **در Git نیستند**. Compose دو متغیرِ **الزامی** را از یک فایل محلیِ gitignored در ریشهٔ repo می‌خواند؛ اگر نبودند، **Compose fail می‌شود**:

```bash
# ۱) تولید مقادیر موقتِ تست (نه secretِ production واقعی)
openssl rand -hex 12   # -> POSTGRES_PASSWORD
openssl rand -hex 32   # -> SECRET_KEY

# ۲) ساخت فایل .env در ریشهٔ repo (gitignored؛ هرگز commit نمی‌شود)
cat > .env <<'EOF'
POSTGRES_PASSWORD=<مقدار تولیدشده>
SECRET_KEY=<مقدار تولیدشده>
EOF
# قالبِ آماده: .env.test.example (مقادیر خالی)
```

> Compose در نبودِ این دو متغیر **اجرا نمی‌شود**؛ هیچ default/placeholderِ ثابت در `docker-compose.test.yml` نیست. **مقادیر تولیدشده را در log یا commit نگذارید.**

---

## ۵) Dیتابیس تازه و خالی + migration + bootstrap admin (دستور، برای تستر — خودِ ما اجرا نکردیم)

```bash
# ۵.۰) اطمینان از وجود .env در ریشه (POSTGRES_PASSWORD + SECRET_KEY)

# ۵.۱) فقط postgres را بالا بیاور (volume تازه، خالی)
docker compose --env-file .env -f docker-compose.test.yml up -d postgres

# ۵.۲) migration روی DB خالی (ساختن جدول‌ها؛ هیچ داده‌ای اضافه نمی‌کند)
docker compose --env-file .env -f docker-compose.test.yml run --rm --entrypoint "" backend \
    python -m alembic upgrade head

# ۵.۳) ساخت حساب admin با CLI تعاملیِ امن (پاسورد مخفی، بدون default)
#     --rm -it : ترمینال تعاملی (TTY) تا getpass ورودی را واقعاً مخفی کند.
#     (از -T استفاده نکنید؛ برای پنهان‌سازی ورودی، TTY + stdin لازم است.)
docker compose --env-file .env -f docker-compose.test.yml run --rm -it --entrypoint "" backend \
    python scripts/bootstrap_admin.py
#   → APP_ENV باید ci باشد (دستور در container، APP_ENV=ci را می‌گیرد؛ در غیر این صورت CLI متوقف می‌شود).
#   → email/نام/organization را می‌پرسد، سپس password را با getpass از TTY می‌گیرد (در ترمینال عینک/echo ندارد).
#   → Organization + User + Membership(role=admin) می‌سازد و commit می‌کند؛ مقادیر secret/گذرواژه را log نمی‌کند.

# بررسیِ غیرتعاملیِ «echo/log نشدن گذرواژه» (بدون لمس DB واقعی، ورودی آزمایشی/غیرواقعی):
#   - CLI مقدار گذرواژه را هرگز print/log نمی‌کند (فقط email و شناسه‌ها چاپ می‌شوند).
#   - در CI/غیرتعاملی:  ... run --rm --entrypoint "" backend python scripts/bootstrap_admin.py
#     با خط‌ورودی پیش‌ساخته؛ اگر ورودی غیرتطبیقی باشد CLI متوقف می‌شود (fail-closed).
#   - تستِ واحدِ mock: backend/tests/test_bootstrap_admin.py::test_password_is_never_printed_on_success
#     (استاندارد‌سازی‌شده، بدون DB؛ در محیط ایزوله اجرا می‌شود).

# ۵.۴) حالا stack کامل
docker compose --env-file .env -f docker-compose.test.yml up -d
```

> همهٔ دستورات بالا **مستندند** و **خودِ ما اجرا نکرده‌ایم**؛ اجرا روی VM توسط تستر است.

---

## ۶) health check (liveness-only؛ **not** DB readiness)

```bash
# API از طریق proxy (backend پورت host ندارد؛ تنها مسیرِ واقعی p4173 است)
curl -s http://localhost:4173/barnamehsaz/api/v1/health   # -> {"status":"ok"} (liveness فقط)
curl -s http://localhost:4173/barnamehsaz/                  # -> HTML SPA

# health **اتصال DB را نمی‌سنجد**؛ برای readiness DB باید migration اجرا شده باشد (بخش ۵.۲).
```

---

## ۷) volume و persistence (مهم)

- volume نام‌دار `postgres_test_data` **پس از `docker compose down` خالی نمی‌شود**؛ داده‌ها باقی می‌مانند.
- **فقط روی VM آزمایشی** و با هشدارِ **حذفِ کاملِ داده**: `docker compose -f docker-compose.test.yml down -v` (volume را حذف می‌کند؛ بعداً migration را دوباره اجرا کنید). **روی هر محیطِ غیرآزمایشی هرگز `down -v` را اجرا نکنید.**

---

## ۸) smoke test / سناریوهای تست

> نتیجهٔ مورد انتظار **طراحی‌شده** است؛ تا اجرای واقعی روی VM، **تأییدنشده (unverified end-to-end)** گزارش می‌شود.

**S1 — ورود admin** (پیش‌شرط: stack بالا + bootstrap admin)
- `POST http://localhost:4173/barnamehsaz/api/v1/auth/login` → 200 + `access_token`؛ `must_change_password=false`.

**S2 — ساخت چرخه** (admin, token)
- `POST /barnamehsaz/api/v1/phase2/cycles` → 201.

**S3 — بایگانی چرخه** (admin)
- `POST /barnamehsaz/api/v1/phase2/cycles/<id>/archive` → 200؛ UI با ConfirmDialog.

**S4 — preflight + solver** (admin)
- `POST .../preflight`؛ سپس `POST .../solve`؛ `can_publish` واقعی.

**S5 — نقش unit_manager** (یک user با role unit_manager)
- `GET /phase2/...` فقط دادهٔ unit خودش؛ archive/ویرایشِ admin-only غیرفعال.

> تا اجرای واقعی روی VM، S1–S5 **موفقِ تأییدنشده**‌اند.

---

## ۹) عیب‌یابی

| علامت | علت / اقدام |
|---|---|
| Compose با خطای «required variable ... missing a value» fail می‌شود | `.env` (ریشه) را با `POSTGRES_PASSWORD` و `SECRET_KEY` بسازید؛ `--env-file .env` را بفرستید. |
| `backend` unhealthy | `docker compose ... logs backend`؛ آیا migration اجرا شده؟ `DB_HOST=postgres`؟ |
| `401` در login | آیا bootstrap admin اجرا شده؟ گذرواژهٔ انتخابی؟ |
| `500`/`404` در SPA API call | `VITE_API_TARGET` باید **bare** `http://backend:8000` باشد (بدون `/api/v1`)؛ proxy پیشوند را strip می‌کند. |
| DB خالی نیست/seed شده | `APP_ENV=ci` باشد (نه development/test که seed می‌زند). |

---

## ۱۰) PWA (محدودیتِ صریح)

- در این نسخه `manifest` / `service worker` / `icon` **وجود ندارد** → **آمادهٔ نصب نیست**.
- هیچ دادهٔ خصوصی/API **cache** نمی‌شود (service worker اصلاً نداریم).
- این مورد **باقی‌مانده** است؛ برای installable شدن باید manifest/SW/icon اضافه و HTTPS تأیید شود.

---

*پایان راهنمای تست Ubuntu 26.04 + Docker Compose (hotfix 10.2).*
