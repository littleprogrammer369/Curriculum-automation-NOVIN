# نقشه راه — ROADMAP_FA.md

**نسخه:** 1.0.0  
**تاریخ:** ۱۴۰۵/۰۸/۲۰ (2026-11-11)

---

## مرحلهٔ فعلی: تکمیل تست و استقرار

### مرحله ۱ — اجرای تست‌ها (critical)
```bash
# 1.1 تنظیم DB تست روی port 5434
sudo -u postgres psql -p 5434 -c "CREATE USER barnamehsaz WITH PASSWORD '...';"
sudo -u postgres psql -p 5434 -c "CREATE DATABASE barnamehsaz_novin_test OWNER barnamehsaz;"

# 1.2 اعمال migration
APP_ENV=test DB_PORT=5434 alembic upgrade head

# 1.3 اجرای تست‌ها
python -m pytest tests/ -v --tb=short
```

### مرحله ۲ — استقرار روی Ubuntu Server
```bash
# طبق راهنمای DEPLOY_UBUNTU24_APACHE_POSTGRES_FA.md
# venv → systemd service → Apache reverse proxy → production
```

### مرحله ۳ — smoke test و validation
- health check API endpoint
- login/register flow
- CRUD planning cycles
- full solve run + publish + export

---

## فاز بعدی (Phase 5+)

### بهبود UI/UX
- [ ] افزودن Jalali date picker حرفه‌ای
- [ ] drag-and-drop برای زمان‌بندی
- [ ] dark mode
- [ ] responsive design for tablets

### افزودن قابلیت‌ها
- [ ] export CSV
- [ ] notification system (email/otp reminders)
- [ ] bulk operations for resources
- [ ] reporting dashboard analytics

### تقویت security
- [ ] rate limiting به ازای per-user نه per-ip
- [ ] CSRF protection
- [ ] HTTPS-only enforcement in prod
- [ ] audit log retention policy

### performance
- [ ] database query optimization
- [ ] caching layer (Redis optional)
- [ ] pagination for large lists
- [ ] background task processing (celery/redis)

---

## اولویت‌بندی پیشنهادی

| اولویت | کار | ارزش |
|---------|------|------|
| P0 | اجرای تست‌ها | حیاتی |
| P0 | استقرار روی سرور تولید | حیاتی |
| P1 | UI improvements | بالا |
| P1 | notification system | بالا |
| P2 | bulk operations | متوسط |
| P2 | report dashboard | متوسط |
| P3 | caching layer | پایین |
| P3 | celery async tasks | پایین |

---

*پایان نقشه راه.*