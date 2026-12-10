#!/usr/bin/env python3
"""Seed demo accounts into the local development/test database.

Usage (run from the backend/ directory):
    cd backend
    python scripts/seed_demo_accounts.py

GUARD: Refuses to run when APP_ENV is 'production' or 'prod'.
"""
import os
import sys

# --- Production guard (fail-closed): refuse unless APP_ENV is explicitly
#     "development" or "test".  Empty, unknown, production, prod, or any
#     other value is rejected BEFORE any DB import or connection. ---
_app_env = os.environ.get("APP_ENV", "")
if _app_env not in ("development", "test"):
    print(f"FATAL: seed_demo_accounts.py refuses to run in APP_ENV={_app_env!r}.")
    print("Allowed values: 'development' or 'test'.")
    print("This script is for local development / testing only.")
    sys.exit(1)

# Ensure the backend/ directory is on sys.path so `app.*` imports resolve.
# When run as `python scripts/seed_demo_accounts.py` from backend/, the CWD
# is already backend/. We add the script's parent-of-parent as a fallback
# so the script also works when invoked from elsewhere.
_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from app.core.config import get_settings
from app.database import SessionLocal
from app.models.base import Organization, User, Membership
from app.models.phase2 import Unit
from app.core.password_utils import hash_password

settings = get_settings()

def seed_demo_accounts():
    db = SessionLocal()
    try:
        # Check if already seeded
        existing = db.query(User).filter(User.email.like('%@demo.example')).count()
        if existing > 0:
            print(f'Skip: {existing} demo accounts already exist')
            return

        # Create organization
        org = Organization(
            name='دانشگاه آزمایشی نوین',
            slug='novin-university',
            timezone='Asia/Tehran'
        )
        db.add(org)
        db.flush()
        org_id = org.id
        print(f'Organization created: id={org_id}')

        # Create test accounts
        accounts = [
            ('admin@demo.example', 'مدیر کل آزمایشی', 'admin', True),
            ('employee01@demo.example', 'کارمند شماره ۱', 'unit_manager', True),
            ('employee02@demo.example', 'کارمند شماره ۲', 'unit_manager', True),
            ('employee03@demo.example', 'کارمند شماره ۳', 'unit_manager', True),
            ('employee04@demo.example', 'کارمند شماره ۴', 'unit_manager', True),
            ('employee05@demo.example', 'کارمند شماره ۵', 'unit_manager', True),
        ]
        unit_index = 0

        for email, name, role, must_change in accounts:
            user = User(
                email=email,
                password_hash=hash_password('12345678'),
                full_name=name,
                must_change_password=must_change,
                is_active=True,
                organization_id=org_id
            )
            db.add(user)
            db.flush()

            # migration 0014: unit_manager memberships must bind a real unit
            # (check constraint ck_memberships_unit_role_consistency).
            unit_id = None
            if role == 'unit_manager':
                unit_index += 1
                unit = Unit(name=f'Unit {unit_index}', organization_id=org_id)
                db.add(unit)
                db.flush()
                unit_id = unit.id

            membership = Membership(
                user_id=user.id,
                organization_id=org_id,
                role=role,
                unit_id=unit_id
            )
            db.add(membership)
            print(f'Created: {email} ({role}, must_change={must_change})')

        db.commit()
        print('All test accounts seeded successfully')
    finally:
        db.close()

if __name__ == '__main__':
    seed_demo_accounts()
