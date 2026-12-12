# راهنمای استقرار — DEPLOY_UBUNTU24_APACHE_POSTGRES_FA.md

**نسخه:** 1.1.0

> **وضعیت: راهنمای legacy (Ubuntu 24.04 + Apache/systemd).** روشِ فعلیِ تست بر پایهٔ Docker Compose است: **`doc/DEPLOY_UBUNTU26_FA.md` + `docker-compose.test.yml`**. این راهنمای legacy فقط برای ارجاع باقی می‌ماند. **PWA (manifest/service worker/icon) هنوز پیاده‌سازی نشده است** (جزئیات در راهنمای 26).

---

## ۱) نیازمندی‌ها

| مؤلفه | نسخه حداقلی |
|--------|------------|
| Ubuntu Server | 24.04 LTS |
| Python | 3.12+ |
| Node.js | 24.x (توصیه‌شده) / 22.x (پشتیبانی) |
| PostgreSQL | 16+ |
| Apache | 2.4+ |

---

## ۲) بدست آوردن سورس

### روش اصلی: clone مخزن Git
```bash
git clone git@github.com:littleprogrammer369/Curriculum-automation-NOVIN.git
cd Curriculum-automation-NOVIN
```

### روش جایگزین: بستهٔ ZIP (فقط توزیع بدون Git)
بستهٔ `barnamehsaz_novin_handoff.zip` **در مخزن Git نیست** — فقط در پوشهٔ جداگانهٔ `delivery/` موجود است:
```bash
mkdir -p /opt/barnamehsaz-novin
cd /opt/barnamehsaz-novin
unzip ~/downloads/barnamehsaz_novin_handoff.zip
```

> **توجه:** `node_modules/`، `.venv/`، `dist/`، `__pycache__/` و `.env` در هیچ‌کدام از این بسته‌ها نیستند.

---

## ۳) ساخت پایگاه‌داده

نام‌ها با `backend/.env.example` و `docker-compose.yml` هماهنگ‌اند:

| محیط | نام DB | پورت |
|---|---|---|
| development | `barnamehsaz_novin_dev` | 5433 |
| test | `barnamehsaz_novin_test` | 5434 |
| production | `barnamehsaz_novin` | 5432 |

```sql
CREATE USER barnamehsaz WITH PASSWORD '<secure_password>';
CREATE DATABASE barnamehsaz_novin OWNER barnamehsaz;
GRANT ALL PRIVILEGES ON DATABASE barnamehsaz_novin TO barnamehsaz;
```

> نام‌های DB در migrationها و `config.py` ثابت‌اند؛ تغییر نام بعد از migration consistency را می‌شکند.

### محدود کردن دسترسی
- DB port فقط از localhost: `sudo ufw allow from localhost to port 5432`
- Apache فقط port 80/443 را expose کند

---

## ۴) ساخت venv و نصب وابستگی‌ها

```bash
cd /opt/barnamehsaz-novin
python3.12 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.lock.txt
```

> `requirements.lock.txt` نسخه‌های دقیق pin شده دارد. `requirements.txt` فقط حداقل نسخه است.

---

## ۵) تنظیم env

```bash
cd /opt/barnamehsaz-novin
cp backend/.env.example backend/.env
# ویرایش backend/.env:
#   SECRET_KEY=<random-64-char>
#   DB_PASSWORD=<your-db-password>
#   DB_NAME=barnamehsaz_novin
#   DB_PORT=5432
#   APP_ENV=production
```

> مقدارهای `.env` محرمانه هستند و نباید در مستندات یا log ظاهر شوند.

---

## ۶) backup پیش از migration

```bash
pg_dump -U barnamehsaz barnamehsaz_novin > backup_pre_migration.sql
```

---

## ۷) اجرای Alembic migration

```bash
cd /opt/barnamehsaz-novin/backend
source ../venv/bin/activate
APP_ENV=production alembic upgrade head
```

بررسی:
```bash
alembic current
alembic history
```

> ۱۵ migration (0001-0015) در `backend/alembic/versions/` وجود دارند.

---

## ۸) اجرای backend تحت systemd

```ini
# /etc/systemd/system/barnamehsaz-novin.service
[Unit]
Description=BarnamehSaz Novin Backend
After=network.target postgresql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/barnamehsaz-novin/backend
EnvironmentFile=/opt/barnamehsaz-novin/backend/.env
Environment="PATH=/opt/barnamehsaz-novin/venv/bin"
ExecStart=/opt/barnamehsaz-novin/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable barnamehsaz-novin
sudo systemctl start barnamehsaz-novin
```

---

## ۹) build و serve فرانت‌اند

### build با package-lock (قابل بازتولید)
```bash
cd /opt/barnamehsaz-novin/frontend
npm ci
npm run build
```

> Vite `base: '/barnamehsaz/'` است. assetها با پیش‌فصل `/barnamehsaz/assets/...` reference می‌شوند.

### توضیح تنظیم build-time `VITE_API_BASE`

> - **`VITE_API_BASE` هنگام build در bundle قرار می‌گیرد و runtime override نیست.** Vite متغیر `VITE_API_BASE` را در زمان `npm run build` در bundle ثابت (bake) می‌کند؛ تغییر مقدار آن در runtime، پیشوند API در bundle را عوض نمی‌کند.
> - **نمونهٔ build:** `frontend/.env.production.example` فقط مرجعِ غیرمحرمانهٔ تنظیم build است. هنگام استقرار آن را به `frontend/.env.production` کپی کرده و `VITE_API_BASE=/barnamehsaz/api/v1` را وارد کنید؛ **`.env.production` واقعی در Git نگه‌داشته نمی‌شود** (خارج از Git می‌ماند).
> - **مقدار dev و Vite proxy تغییر نمی‌کند:** تنظیمات پیش‌فرض dev (فایل `.env.example`) و Vite dev-proxy دست‌نخورده باقی می‌مانند؛ فقط مقدار build-time `VITE_API_BASE` افزوده شده است.

### Apache VirtualHost

```apache
<VirtualHost *:80>
    ServerName barnamehsaz.example.com

    # API proxy: /barnamehsaz/api/v1/ → backend /api/v1/
    # VITE_API_BASE = /barnamehsaz/api/v1 (in .env.production)
    # Apache /barnamehsaz را strip می‌کند تا backend /api/v1/... بگیرد
    ProxyPreserveHost On
    ProxyPass /barnamehsaz/api/v1/ http://127.0.0.1:8000/api/v1/
    ProxyPassReverse /barnamehsaz/api/v1/ http://127.0.0.1:8000/api/v1/

    # SPA static files
    Alias /barnamehsaz /opt/barnamehsaz-novin/frontend/dist
    <Directory /opt/barnamehsaz-novin/frontend/dist>
        Options FollowSymLinks
        AllowOverride None
        Require all granted
    </Directory>

    # SPA fallback: non-file, non-API requests → index.html
    RewriteEngine On
    RewriteBase /barnamehsaz/
    RewriteCond %{REQUEST_FILENAME} !-f
    RewriteCond %{REQUEST_FILENAME} !-d
    RewriteCond %{REQUEST_URI} !^/barnamehsaz/api/
    RewriteRule ^(.*)$ /barnamehsaz/index.html [L]

    ErrorLog ${APACHE_LOG_DIR}/barnamehsaz-error.log
    CustomLog ${APACHE_LOG_DIR}/barnamehsaz-access.log combined
</VirtualHost>
```

### فعال‌سازی
```bash
sudo a2enmod proxy proxy_http rewrite alias headers
sudo systemctl reload apache2
```

---

## ۱۰) health check و log

### liveness (بدون DB)
```bash
curl http://127.0.0.1:8000/api/v1/health
# Expected: {"status":"ok"}
```

> **توضیح:** لایونس فقط — بررسی اتصال DB نمی‌کند.

### root (legacy)
```bash
curl http://127.0.0.1:8000/
# Expected: {"service":"برنامه‌ساز نوین","status":"operational",...}
```

### log
```bash
sudo journalctl -u barnamehsaz-novin -f
sudo tail -f /var/log/apache2/barnamehsaz-error.log
```

---

## ۱۱) backup و restore

```bash
pg_dump -U barnamehsaz barnamehsaz_novin > backup_$(date +%Y%m%d).sql
psql -U barnamehsaz barnamehsaz_novin < backup_latest.sql
alembic downgrade base
```

---

## ۱۲) smoke test

```bash
# Liveness (thru Apache)
curl -s http://localhost/barnamehsaz/api/v1/health | jq .
# Expected: {"status":"ok"}

# SPA
curl -s http://localhost/barnamehsaz/ | grep -o "<title>.*</title>"

# API (with auth)
curl -s http://localhost/barnamehsaz/api/v1/phase2/planning-cycles \
  -H "Authorization: Bearer <token>"
```

---

## ۱۳) وضعیت تست‌ها

| دسته | وضعیت |
|---|---|
| بدون DB (password, seed-guard, regressions) | ✅ اجرا شده (23/23) |
| تست‌های DB (auth, phase2-4, RBAC, export, access-control) | ❌ **اجرا نشده** — نیاز به PostgreSQL port 5434 |
| Migrations 0001-0015 | ❌ **اجرا نشده** — نیاز به DB |
| E2E / UI | ❌ **اجرا نشده** — نیاز به سرور فعال |

> **قانون:** هیچ migration، reset، یا تغییر volume بدون تأیید صریح DBA انجام نمی‌شود.

---

*پایان راهنمای استقرار.*
