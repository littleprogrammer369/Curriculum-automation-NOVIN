# راهنمای استقرار و تست — Ubuntu 26.04 LTS + Docker Compose (VM تست)

**نسخه:** 1.0.0
**وضعیت محصول:** «کاندیدای آمادهٔ تست» (test-ready) — **نه** تأییدشده برای production.
**منبع:** فقط بر پایهٔ سورس واقعی همین مخزن (backend FastAPI + frontend Vite + PostgreSQL 16). چیزِ حدسی نیست.

> **legacy:** راهنمای قدیمی `DEPLOY_UBUNTU24_APACHE_POSTGRES_FA.md` (Apache/systemd) **legacy** است؛ روشِ فعلیِ تست، این راهنما + `docker-compose.test.yml` است.

---

## ۱) معماری واقعی (از سورس)

| لایه | واقعیتِ سورس |
|---|---|
| Backend | FastAPI/uvicorn؛ پیشوند API = `/api/v1` (`api_prefix` در `app/core/config.py`)؛ health = `GET /api/v1/health` (فقط liveness) |
| Frontend | React + Vite؛ `base:'/barnamehsaz/'`؛ `VITE_API_BASE=/barnamehsaz/api/v1` در build **bake** می‌شود؛ reverse-proxy `/barnamehsaz/api/v1/` → backend `/api/v1/` |
| DB | PostgreSQL 16؛ `barnamehsaz_novin_test`؛ **تازه و خالی** (no seed) |
| Routing | Apache/ProxyPass معادل: `/barnamehsaz/api/v1/ → http://<backend>:8000/api/v1/` (در Compose توسط Vite preview پیاده) |

`docker-compose.test.yml` این توپولوژی را می‌سازد: `postgres` (خالی) + `backend` (uvicorn, `APP_ENV=ci` که seed را خاموش می‌کند) + `frontend` (vite preview با proxy).

---

## ۲) پیش‌نیازها

- Ubuntu 26.04 LTS (VM خالی)
- Docker Engine + Docker Compose (نصب رسمی از `docs.docker.com`)
- Python 3.12+ / Node.js 22 یا 24 (فقط برای build خارج از کانتینر لازم نیست؛ Dockerfileها همه را install می‌کنند)

نصب رسمی Docker:
```bash
# منابع رسمی Docker؛ این دستورات فقط مستندند — اجرا توسط تستر
# install docker engine + compose plugin (از docs.docker.com/engine/get-started/install)
```

Firewall (فقط پورت‌های لازم را باز کن؛ DB **فقط داخلی** شبکهٔ Compose بماند):
```bash
sudo ufw allow 22/tcp        # ssh
sudo ufw allow 8000/tcp      # backend health/API (برای smoke test محلی)
sudo ufw allow 4173/tcp      # frontend (vite preview)
# پورت 5432 (DB) به host expose نمی‌شود؛ فقط درون شبکهٔ docker قابل دسترس است.
```

---

## ۳) دریافت نسخه
```bash
git clone git@github.com:littleprogrammer369/Curriculum-automation-NOVIN.git
cd Curriculum-automation-NOVIN
# نسخهٔ مرجع این فاز: <HEAD> (به‌روز رسانی‌شده از origin/main)
```

---

## ۴) secret (بدون commit، بدون log)

مقادیر `.env` محرمانه‌اند و **نیستند** در Git. در Compose، مقادیر به‌صورت placeholder گذاشته‌شده‌اند (`test_pw_placeholder`, `test_secret_key_placeholder`). تستر **باید** پیش از اجرای stack مقادیر واقعیِ **موقت-تست** تعریف کند (نه secret واقعی production):
```bash
# تولید 64-hex برای SECRET_KEY (موقت تست):
openssl rand -hex 32
# تولید گذرواژهٔ موقت برای DB:
openssl rand -hex 12
# مقادیر را در فایل محلی (خارج از Git) نگه دارید و در مقادیر `environment:` سرویس‌ها جایگزین کنید.
# هیچ‌گاه مقادیر را در log یا commit قرار ندهید.
```

> این placeholderها **نه** default seed و **نه** secret واقعی production هستند.

---

## ۵) Dیتابیس تازه و خالی + migration + bootstrap admin (دستور، برای تستر — خودِ ما اجرا نکردیم)

```bash
# ۵.۱) فقط postgres را بالا بیاور (volume تازه، خالی)
docker compose -f docker-compose.test.yml up -d postgres

# ۵.۲) migration روی DB خالی (ساختن جدول‌ها؛ هیچ داده‌ای اضافه نمی‌کند)
docker compose -f docker-compose.test.yml run --rm --entrypoint "" backend \
    python -m alembic upgrade head

# ۵.۳) ساخت حساب admin با CLI تعاملیِ امن (پاسورد مخفی، بدون default)
docker compose -f docker-compose.test.yml run -T --rm --entrypoint "" backend \
    python scripts/bootstrap_admin.py
#   → email/نام/organization را می‌پرسد، سپس password را با getpass (مخفی) می‌گیرد.
#   → یک Organization + User + Membership(role=admin) می‌سازد و commit می‌کند.
#   → هیچ default password ندارد و secret را log نمی‌کند.

# ۵.۴) حالا stack کامل
docker compose -f docker-compose.test.yml up -d
```

> همهٔ دستورات بالا **مستندند** و **خودِ ما اجرا نکرده‌ایم**؛ اجرا روی VM توسط تستر است.

---

## ۶) health check
```bash
curl -s http://localhost:8000/api/v1/health   # -> {"status":"ok"}
curl -s http://localhost:4173/barnamehsaz/    # -> HTML SPA
```

---

## ۷) smoke test / سناریوهای تست

> نتیجهٔ مورد انتظار زیرها **طراحی‌شده** است؛ تا زمانی که روی VM واقعی اجرا نشود، **تأییدنشده (unverified end-to-end)** گزارش می‌شود.

**S1 — ورود admin** (پیش‌شرط: stack بالا + bootstrap admin اجرا شده)
- گام: `POST /barnamehsaz/api/v1/auth/login` با admin bootstrap → بستر `access_token`.
- مورد انتظار: 200 + `access_token`؛ `must_change_password=false`.

**S2 — یک چرخه بساز** (admin, token)
- `POST /barnamehsaz/api/v1/phase2/cycles` → 201.

**S3 — بایگانی چرخه** (admin)
- `PUT/POST /barnamehsaz/api/v1/phase2/cycles/<id>/archive` → 200؛ UI با ConfirmDialog.

**S4 — preflight + solver** (admin, با دادهٔ کافی)
- `POST /barnamehsaz/api/v1/phase2/preflight`؛ سپس `POST .../solve`؛ `can_publish` واقعی.

**S5 — نقش unit_manager** (یک user با role unit_manager از طریق register admin)
- `GET /phase2/...` فقط دادهٔ unit خودش؛ archive/ویرایشِ admin-only غیرفعال.

> تا اجرای واقعی روی VM، S1–S5 **موفقِ تأییدنشده**‌اند.

---

## ۸) عیب‌یابی

| علامت | علت / اقدام |
|---|---|
| `backend` unhealthy | `docker logs barnamehsaz-backend`؛ آیا migration اجرا شده؟ آیا `DB_HOST=postgres` درست است؟ |
| `401` در login | آیا bootstrap admin اجرا شده؟ گذرواژهٔ انتخابی؟ |
| `500` در SPA API call | آیا `VITE_API_TARGET=http://backend:8000/api/v1` و prefix `/barnamehsaz/api/v1` ست شده؟ |
| DB خالی نیست/seed شده | اطمینان کن `APP_ENV=ci` است (نه development/test که seed می‌زند). |

---

## ۹) PWA (محدودیتِ صریح)

- در این نسخه `manifest` / `service worker` / `icon` **وجود ندارد** → **آمادهٔ نصب (installable) نیست**.
- هیچ دادهٔ خصوصی/API **cache** نمی‌شود (چون service worker اصلاً نداریم).
- این مورد **باقی‌مانده** است؛ برای installable شدن باید manifest/SW/icon اضافه و HTTPS تأیید شود.

---

*پایان راهنمای تست Ubuntu 26.04 + Docker Compose.*
