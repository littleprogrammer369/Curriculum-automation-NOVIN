"""Unit tests for the interactive admin bootstrap CLI (backend/scripts/bootstrap_admin.py).

Fully mocked -- no DB queries are issued inside the test bodies. The real
hash_password (argon2) is exercised; the SQLAlchemy session is faked. The
module-level `from app.database import SessionLocal` import is safe in the test
environment (lazy engine). The test file lives under backend/tests/ so pytest
still collects conftest.py, which pins the isolated test DB on port 5434 (see
conftest.py); this test does not issue any SQL of its own.
"""
from unittest import mock
import pytest

from app.models.base import Organization, User, Membership
from scripts import bootstrap_admin as ba


class _Query:
    def __init__(self, result):
        self._r = result
    def filter(self, *a, **k):
        return self
    def first(self):
        return self._r


class FakeDB:
    def __init__(self, existing_org=None, existing_user=None):
        self._org = existing_org
        self._user = existing_user
        self.added = []
        self.flush_count = 0
        self.committed = False
        self.rolled = False
        self._closed = False

    def query(self, model):
        if model is Organization:
            return _Query(self._org)
        if model is User:
            return _Query(self._user)
        return _Query(None)

    def add(self, obj):
        self.added.append(obj)
        if isinstance(obj, Organization) and getattr(obj, "id", None) is None:
            obj.id = 1
        if isinstance(obj, User) and getattr(obj, "id", None) is None:
            obj.id = 1

    def flush(self):
        self.flush_count += 1

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled = True

    def close(self):
        self._closed = True


# ---- bootstrap() logic -------------------------------------------------------

def test_bootstrap_creates_org_user_and_admin_membership():
    db = FakeDB(existing_org=None, existing_user=None)
    res = ba.bootstrap(db, "a@example.org", "Admin", "password123", "Org", "org")
    assert res["org_id"] == 1
    assert res["user_id"] == 1
    names = [type(o).__name__ for o in db.added]
    assert "Organization" in names and "User" in names and "Membership" in names
    user = next(o for o in db.added if isinstance(o, User))
    assert user.password_hash != "password123"      # stored as a hash, never plaintext
    mem = next(o for o in db.added if isinstance(o, Membership))
    assert mem.role == "admin" and mem.unit_id is None and mem.user_id == 1


def test_bootstrap_reuses_existing_org():
    org = Organization(name="Org", slug="org", timezone="Asia/Tehran")
    org.id = 7
    db = FakeDB(existing_org=org, existing_user=None)
    res = ba.bootstrap(db, "a@example.org", "Admin", "password123", "Org", "org")
    assert res["org_id"] == 7
    assert not any(isinstance(o, Organization) for o in db.added)   # no new org


def test_bootstrap_rejects_duplicate_email():
    existing = User(email="dup@example.org", password_hash="x", full_name="D")
    db = FakeDB(existing_org=Organization(slug="o"), existing_user=existing)
    with pytest.raises(ValueError):
        ba.bootstrap(db, "dup@example.org", "Admin", "password123", "Org", "o")


# ---- main() flow -------------------------------------------------------------

def test_cli_has_no_default_password():
    # The module must not ship a default/seed password constant.
    assert not any(hasattr(ba, n) and isinstance(getattr(ba, n), str)
                   for n in ("DEFAULT_PASSWORD", "DEFAULT_PASS", "SEED_PASSWORD"))


def test_main_password_mismatch_aborts_without_db():
    with mock.patch.object(ba.getpass, "getpass", side_effect=["abc123", "abc999"]), \
         mock.patch.object(ba, "input", side_effect=["a@x", "Admin", "Org", "org"]), \
         mock.patch.object(ba, "SessionLocal", lambda: pytest.fail("SessionLocal must not be called")):
        assert ba.main() == 1


def test_main_short_password_aborts_without_db():
    with mock.patch.object(ba.getpass, "getpass", side_effect=["abc1", "abc1"]), \
         mock.patch.object(ba, "input", side_effect=["a@x", "Admin", "Org", "org"]), \
         mock.patch.object(ba, "SessionLocal", lambda: pytest.fail("SessionLocal must not be called")):
        assert ba.main() == 1


def test_main_success_commits_and_uses_getpass():
    db = FakeDB(existing_org=None, existing_user=None)
    with mock.patch.object(ba.getpass, "getpass", side_effect=["password123", "password123"]), \
         mock.patch.object(ba, "input", side_effect=["a@x", "Admin", "Org", "org"]), \
         mock.patch.object(ba, "SessionLocal", return_value=db):
        assert ba.main() == 0
    assert db.committed is True


# ---- Phase 10.2 hotfix: strict APP_ENV guard + no-secret-in-log --------------

def test_require_allowed_env_accepts_ci():
    # 'ci' is the only explicitly-allowed test env for this CLI; must not raise.
    ba.require_allowed_env("ci")


@pytest.mark.parametrize("bad_env", ["", None, "production", "prod", "development", "test"])
def test_require_allowed_env_rejects_empty_or_unknown(bad_env):
    # Empty/undefined or any non-allowed value must stop the CLI (SystemExit).
    with pytest.raises(SystemExit):
        ba.require_allowed_env(bad_env)


def test_password_is_never_printed_on_success():
    """Run main() to a successful commit and prove the password never reaches stdout."""
    import contextlib
    import io

    db = FakeDB(existing_org=None, existing_user=None)
    password = "S3cretPasswordUsedInTest"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        with mock.patch.object(ba.getpass, "getpass", side_effect=[password, password]), \
             mock.patch.object(ba, "input", side_effect=["a@x", "Admin", "Org", "org"]), \
             mock.patch.object(ba, "SessionLocal", return_value=db):
            rc = ba.main()
    out = buf.getvalue()
    assert rc == 0
    assert db.committed is True
    # The password (a secret) must not appear anywhere in the printed output.
    assert password not in out
    # And confirm the user was stored with a hash, not the plaintext.
    user = next(o for o in db.added if isinstance(o, User))
    assert user.password_hash != password


def test_cli_has_no_default_password_constant():
    # Re-confirm no default password string is shipped by the module.
    for attr in dir(ba):
        val = getattr(ba, attr)
        if attr.startswith("DEFAULT_") and isinstance(val, str):
            assert attr not in ("DEFAULT_PASSWORD", "DEFAULT_PASS", "SEED_PASSWORD")
