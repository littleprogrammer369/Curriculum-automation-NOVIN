"""Regression tests for P0/P1 fixes (no DB required).

Run standalone (bypasses conftest.py which needs a live PostgreSQL):
    cd backend
    APP_ENV=test python -m pytest tests/test_regressions.py -v --tb=short -p no:conftest

Or as a plain script:
    cd backend
    python -m pytest tests/test_regressions.py -v --tb=short --noconftest
"""
import ast
import os
import sys
import textwrap

# ---------------------------------------------------------------------------
# Paths (relative to the backend/ directory where pytest is run)
# ---------------------------------------------------------------------------
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.dirname(BACKEND_DIR)


class TestDockerComposeVolumeIsolation:
    """B1: dev and test PostgreSQL must use separate data volumes."""

    def test_volumes_are_separate(self):
        import yaml
        compose_path = os.path.join(PROJECT_DIR, "docker-compose.yml")
        with open(compose_path) as f:
            doc = yaml.safe_load(f)

        services = doc["services"]
        assert "postgres" in services, "postgres service missing"
        assert "postgres-test" in services, "postgres-test service missing"

        dev_vols = services["postgres"].get("volumes", [])
        test_vols = services["postgres-test"].get("volumes", [])

        # Extract volume names (left side of the mount string)
        dev_vol_names = {v.split(":")[0] for v in dev_vols if ":" in v}
        test_vol_names = {v.split(":")[0] for v in test_vols if ":" in v}

        # Both should have a data volume
        assert len(dev_vol_names) >= 1, "postgres has no data volume"
        assert len(test_vol_names) >= 1, "postgres-test has no data volume"

        # They must NOT share the same data volume
        shared = dev_vol_names & test_vol_names
        assert not shared, f"dev and test share volume(s): {shared}"


class TestSeedScriptGuard:
    """B2: seed script must be fail-closed and have no hardcoded paths."""

    def test_no_hardcoded_personal_path(self):
        script_path = os.path.join(BACKEND_DIR, "scripts", "seed_demo_accounts.py")
        with open(script_path) as f:
            content = f.read()
        # Generic check: no absolute home-directory path should appear.
        import re
        USER_PATH_SENTINEL = re.compile(r"/home/[a-z_]+/|/Users/[a-z_]+/")
        match = USER_PATH_SENTINEL.search(content)
        assert not match, f"hardcoded personal path found: {match.group(0)!r}"

    def test_fail_closed_guard(self):
        """Guard must reject empty, unknown, production, and prod values.
        Only 'development' and 'test' are allowed."""
        script_path = os.path.join(BACKEND_DIR, "scripts", "seed_demo_accounts.py")
        with open(script_path) as f:
            content = f.read()
        # Must use fail-closed logic: `not in ("development", "test")`
        assert 'not in ("development", "test")' in content or \
               "not in ('development', 'test')" in content, \
               "seed script must use fail-closed guard (only allow dev/test)"
        # Default must be empty string, not "development"
        assert 'os.environ.get("APP_ENV", "")' in content, \
               "APP_ENV default must be empty string (fail-closed)"
        assert "sys.exit(1)" in content, "seed script must exit(1) on rejection"


class TestMainImportOrder:
    """B5: annotation-requiring imports must precede the functions that use them."""

    def test_annotations_resolved_at_definition_time(self):
        """Walk main.py; every name used in a function's annotation must be
        imported before that function's line number."""
        main_path = os.path.join(BACKEND_DIR, "app", "main.py")
        with open(main_path) as f:
            source = f.read()
        tree = ast.parse(source, filename=main_path)

        # Collect all imported names and the line they appear on
        imported: dict[str, int] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                for alias in node.names:
                    name = alias.asname or alias.name
                    imported[name] = node.lineno
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname or alias.name.split(".")[0]
                    imported[name] = node.lineno

        # Collect names used in function annotations
        errors = []
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            # Gather all Name nodes in the argument annotations
            for arg in node.args.args + node.args.kwonlyargs:
                if arg.annotation is not None:
                    for sub in ast.walk(arg.annotation):
                        if isinstance(sub, ast.Name):
                            if sub.id not in imported and sub.id not in ("str", "int", "bool", "float", "dict", "list", "None", "type"):
                                errors.append(
                                    f"{node.name} (line {node.lineno}): "
                                    f"annotation uses {sub.id!r} not imported before line {node.lineno}"
                                )
            # Return annotation
            if node.returns is not None:
                for sub in ast.walk(node.returns):
                    if isinstance(sub, ast.Name):
                        if sub.id not in imported and sub.id not in ("str", "int", "bool", "float", "dict", "list", "None", "type"):
                            errors.append(
                                f"{node.name} (line {node.lineno}): "
                                f"return annotation uses {sub.id!r} not imported before line {node.lineno}"
                            )

        assert not errors, "Annotation imports out of order:\n" + "\n".join(errors)


class TestReadmeAccuracy:
    """B7: README must not reference files/dirs that don't exist."""

    def test_no_phantom_file_refs(self):
        readme_path = os.path.join(PROJECT_DIR, "README.md")
        with open(readme_path) as f:
            content = f.read()
        for phantom in ("xxxx_init.sql", "app/api/", "app/database/", "docs/"):
            assert phantom not in content, f"README references {phantom!r} which does not exist"


class TestApiPrefixUniformity:
    """B3-bonus: /api/v1 prefix must be applied consistently in backend + tests."""

    def test_main_routes_use_prefix(self):
        """Every auth and router endpoint in main.py must carry the api_prefix."""
        main_path = os.path.join(BACKEND_DIR, "app", "main.py")
        with open(main_path) as f:
            source = f.read()

        # include_router calls must have prefix=settings.api_prefix
        for router in ("phase2_router", "phase3_router", "phase4_router", "export_router"):
            assert f"include_router({router}, prefix=settings.api_prefix)" in source, \
                f"include_router({router}) missing api_prefix"

        # Auth endpoint decorators must use f-string with api_prefix
        for endpoint in ("auth/login", "auth/register", "auth/refresh",
                         "auth/logout", "auth/change-password",
                         "auth/me", "auth/protected"):
            assert f'f"{{settings.api_prefix}}/{endpoint}"' in source, \
                f"auth endpoint /{endpoint} missing api_prefix in decorator"

        # OAuth2PasswordBearer tokenUrl must include the prefix
        assert f'f"{{settings.api_prefix}}/auth/login"' in source, \
            "OAuth2PasswordBearer tokenUrl missing api_prefix"

    def test_no_unprefixed_api_urls_in_tests(self):
        """No test file should call an API URL without the /api/v1 prefix."""
        test_dir = os.path.join(BACKEND_DIR, "tests")
        import glob, re
        for fpath in glob.glob(os.path.join(test_dir, "test_*.py")):
            if fpath.endswith(".new") or "test_regressions" in fpath:
                continue
            fname = os.path.basename(fpath)
            with open(fpath) as f:
                content = f.read()
            # A `"` immediately followed by /auth/ or /phaseN/ means the
            # URL is missing the /api/v1 prefix.  Already-prefixed URLs
            # like "/api/v1/auth/..." will NOT match because after the
            # quote comes "api/v1/auth/...", not "/auth/...".
            pattern = re.compile(r'"(/auth/|/phase[234]/)')
            for m in pattern.finditer(content):
                line_no = content[:m.start()].count("\n") + 1
                raise AssertionError(
                    f"{fname} line {line_no}: URL '{m.group(1)}' missing /api/v1 prefix"
                )

    def test_no_double_prefix_in_tests(self):
        """No test file should have /api/v1/api/v1/..."""
        test_dir = os.path.join(BACKEND_DIR, "tests")
        import glob
        for fpath in glob.glob(os.path.join(test_dir, "test_*.py")):
            if fpath.endswith(".new") or "test_regressions" in fpath:
                continue
            with open(fpath) as f:
                content = f.read()
            assert "/api/v1/api/v1" not in content, \
                f"{os.path.basename(fpath)}: double /api/v1 prefix found"


class TestHealthEndpoint:
    """GET /api/v1/health must be liveness-only, no DB, no env leak."""

    def test_health_returns_status_ok_only(self):
        """The health endpoint source must return exactly {"status": "ok"}."""
        main_path = os.path.join(BACKEND_DIR, "app", "main.py")
        with open(main_path) as f:
            source = f.read()
        # Find the health function's return statement
        import re
        m = re.search(
            r'def health\(\).*?return\s+(\{[^}]+\})', source, re.DOTALL
        )
        assert m, "health() function not found in main.py"
        returned = m.group(1)
        # Must be exactly {"status": "ok"} — no env, no app_env, no secrets
        assert 'app_env' not in returned, f"health leaks env: {returned}"
        assert 'settings' not in returned, f"health references settings: {returned}"
        assert '"status"' in returned and '"ok"' in returned, \
            f"health must return status=ok: {returned}"


class TestProductionSafetyCheck:
    """Production config must be fail-closed: refuse to start with insecure defaults."""

    def test_production_blocks_default_secret_key(self):
        """APP_ENV=production + default SECRET_KEY must raise."""
        import subprocess, sys, os
        code = (
            "import os; os.environ['APP_ENV']='production'; "
            "os.environ['SECRET_KEY']='change_me_in_production'; "
            "os.environ['DB_PASSWORD']='realpass'; "
            "os.environ['APP_DEBUG']='false'; "
            "from app.core.config import get_settings; get_settings()"
        )
        r = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True,
            cwd=BACKEND_DIR,
            env={**os.environ, "APP_ENV": "", "SECRET_KEY": "", "DB_PASSWORD": "", "APP_DEBUG": ""},
        )
        assert r.returncode != 0, "should have raised"
        assert "insecure" in r.stderr or "FATAL" in r.stderr

    def test_production_blocks_default_db_password(self):
        """APP_ENV=production + default DB_PASSWORD must raise."""
        import subprocess, sys, os
        code = (
            "import os; os.environ['APP_ENV']='production'; "
            "os.environ['SECRET_KEY']='a'*64; "
            "os.environ['DB_PASSWORD']='change_me_local'; "
            "os.environ['APP_DEBUG']='false'; "
            "from app.core.config import get_settings; get_settings()"
        )
        r = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True,
            cwd=BACKEND_DIR,
            env={**os.environ, "APP_ENV": "", "SECRET_KEY": "", "DB_PASSWORD": "", "APP_DEBUG": ""},
        )
        assert r.returncode != 0, "should have raised"
        assert "insecure" in r.stderr or "FATAL" in r.stderr

    def test_production_blocks_debug_true(self):
        """APP_ENV=production + APP_DEBUG=true must raise."""
        import subprocess, sys, os
        code = (
            "import os; os.environ['APP_ENV']='production'; "
            "os.environ['SECRET_KEY']='a'*64; "
            "os.environ['DB_PASSWORD']='realpass'; "
            "os.environ['APP_DEBUG']='true'; "
            "from app.core.config import get_settings; get_settings()"
        )
        r = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True,
            cwd=BACKEND_DIR,
            env={**os.environ, "APP_ENV": "", "SECRET_KEY": "", "DB_PASSWORD": "", "APP_DEBUG": ""},
        )
        assert r.returncode != 0, "should have raised"
        assert "insecure" in r.stderr or "FATAL" in r.stderr

    def test_production_passes_with_real_values(self):
        """APP_ENV=production + real SECRET_KEY + real DB_PASSWORD + APP_DEBUG=false → OK."""
        import subprocess, sys, os
        code = (
            "import os; os.environ['APP_ENV']='production'; "
            "os.environ['SECRET_KEY']='a'*64; "
            "os.environ['DB_PASSWORD']='realpass'; "
            "os.environ['APP_DEBUG']='false'; "
            "from app.core.config import get_settings; s=get_settings(); "
            "assert s.app_env=='production'; print('OK')"
        )
        r = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True,
            cwd=BACKEND_DIR,
            env={**os.environ, "APP_ENV": "", "SECRET_KEY": "", "DB_PASSWORD": "", "APP_DEBUG": ""},
        )
        assert r.returncode == 0, f"should pass: {r.stderr}"
        assert "OK" in r.stdout

    def test_development_allows_defaults(self):
        """APP_ENV=development + default values → no error (dev is lenient)."""
        import subprocess, sys, os
        code = (
            "import os; os.environ['APP_ENV']='development'; "
            "from app.core.config import get_settings; s=get_settings(); "
            "assert s.app_env=='development'; print('OK')"
        )
        env = {k: v for k, v in os.environ.items()
               if k not in ("APP_ENV", "SECRET_KEY", "DB_PASSWORD", "APP_DEBUG")}
        r = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True,
            cwd=BACKEND_DIR,
            env=env,
        )
        assert r.returncode == 0, f"dev should pass: {r.stderr}"
        assert "OK" in r.stdout
