#!/usr/bin/env python3
"""Interactive bootstrap for an initial admin account.

Creates an Organization (if none with the chosen slug exists), a User with a
hashed password, and a Membership with role='admin' (unit_id NULL). The
password is read via getpass (never echoed to the terminal or shell history)
and there is NO default password. Secrets are never printed to the log.

Usage (from the backend/ directory, with a reachable DB and a .env file):
    cd backend
    python scripts/bootstrap_admin.py

GUARD: Refuses to run when APP_ENV is 'production' or 'prod'.
This is a manual, one-off bootstrap for a fresh database.
"""
import os
import sys
import getpass

# --- Production guard (fail-closed) ---
_app_env = os.environ.get("APP_ENV", "development")
if _app_env in ("production", "prod"):
    print("FATAL: bootstrap_admin.py refuses to run in APP_ENV=production/prod.")
    print("Run it against a local 'development' or 'test' database instead.")
    sys.exit(1)

# Ensure the backend/ directory is on sys.path so `app.*` imports resolve.
_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from app.database import SessionLocal
from app.models.base import Organization, User, Membership
from app.core.password_utils import hash_password

DEFAULT_ADMIN_EMAIL = "admin@example.org"
DEFAULT_ADMIN_NAME = "Administrator"
DEFAULT_ORG_NAME = "Organization"
DEFAULT_ORG_SLUG = "organization"


def bootstrap(db, email, full_name, password, org_name, org_slug):
    """Create org (if missing), a user (hashed password), and an admin role.

    Does NOT commit; the caller commits. Raises ValueError if a user with the
    same email already exists. All values are ORM objects (no raw SQL).
    """
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if org is None:
        org = Organization(name=org_name, slug=org_slug, timezone="Asia/Tehran")
        db.add(org)
        db.flush()

    existing = db.query(User).filter(User.email == email).first()
    if existing is not None:
        raise ValueError(f"user with email {email!r} already exists")

    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        is_active=True,
        must_change_password=False,
        organization_id=org.id,
    )
    db.add(user)
    db.flush()

    membership = Membership(
        user_id=user.id,
        organization_id=org.id,
        role="admin",
        unit_id=None,
    )
    db.add(membership)
    db.flush()
    return {"org_id": org.id, "user_id": user.id}


def main():
    email = input(f"Admin email [{DEFAULT_ADMIN_EMAIL}]: ").strip() or DEFAULT_ADMIN_EMAIL
    full_name = input(f"Full name [{DEFAULT_ADMIN_NAME}]: ").strip() or DEFAULT_ADMIN_NAME
    org_name = input(f"Organization name [{DEFAULT_ORG_NAME}]: ").strip() or DEFAULT_ORG_NAME
    org_slug = input(f"Organization slug [{DEFAULT_ORG_SLUG}]: ").strip() or DEFAULT_ORG_SLUG

    password = getpass.getpass("Password (hidden, min 8 chars): ")
    confirm = getpass.getpass("Confirm password: ")
    if password != confirm:
        print("FATAL: passwords do not match. Aborting; nothing written.")
        return 1
    if len(password) < 8:
        print("FATAL: password too short (min 8). Aborting; nothing written.")
        return 1

    db = SessionLocal()
    try:
        res = bootstrap(db, email, full_name, password, org_name, org_slug)
        db.commit()
        print(f"Created admin {email!r} (user id={res['user_id']}) in organization id={res['org_id']}.")
        print("The password was not stored in this log. Store it in a secrets manager.")
        return 0
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        print(f"Bootstrap failed: {exc}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
