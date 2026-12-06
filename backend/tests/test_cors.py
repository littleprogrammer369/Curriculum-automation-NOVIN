"""Unit tests for CORS configuration (app/core/cors.py + production guard).

No database required: the production-safety check and the CORSMiddleware
behavior are exercised in isolation. ``TestClient`` is used WITHOUT a
context manager so no app lifespan/startup events (DB seeding) run.
"""
import pytest

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.testclient import TestClient

from app.core.cors import build_cors_kwargs, parse_cors_origins
from app.core.config import Settings, _production_safety_check


def _settings(**kw) -> Settings:
    """Build Settings with explicit overrides (env vars do not leak in)."""
    return Settings(**kw)


class TestParseCorsOrigins:
    def test_empty_inputs_yield_empty_list(self):
        assert parse_cors_origins("") == []
        assert parse_cors_origins(",, ,,,") == []

    def test_trims_and_dedupes_preserving_order(self):
        assert parse_cors_origins(
            " https://a.com , http://b.com ,https://a.com "
        ) == ["https://a.com", "http://b.com"]

    def test_single_origin(self):
        assert parse_cors_origins("http://127.0.0.1:5173") == ["http://127.0.0.1:5173"]


class TestBuildCorsKwargs:
    def test_explicit_allowlist(self):
        kwargs = build_cors_kwargs(
            _settings(cors_allow_origins="https://a.com,https://b.com")
        )
        assert kwargs["allow_origins"] == ["https://a.com", "https://b.com"]
        assert kwargs["allow_credentials"] is True
        assert "allow_origin_regex" not in kwargs

    def test_empty_allowlist_falls_back_to_permissive_echo(self):
        kwargs = build_cors_kwargs(_settings(cors_allow_origins=""))
        assert kwargs.get("allow_origin_regex") == ".*"
        assert "allow_origins" not in kwargs
        assert kwargs["allow_credentials"] is True

    def test_never_wildcard_with_credentials(self):
        for raw in ("", "https://a.com"):
            kwargs = build_cors_kwargs(_settings(cors_allow_origins=raw))
            assert kwargs.get("allow_origins") != ["*"]
            assert kwargs["allow_credentials"] is True


class TestProductionGuard:
    def test_production_without_allowlist_fails_closed(self):
        s = _settings(
            app_env="production",
            secret_key="k" * 64,
            db_password="real_password_123",
            app_debug=False,
            cors_allow_origins="",
        )
        with pytest.raises(RuntimeError, match="CORS_ALLOW_ORIGINS"):
            _production_safety_check(s)

    def test_production_with_allowlist_passes(self):
        s = _settings(
            app_env="production",
            secret_key="k" * 64,
            db_password="real_password_123",
            app_debug=False,
            cors_allow_origins="https://app.example.com,https://api.example.com",
        )
        _production_safety_check(s)  # must not raise

    def test_dev_env_guard_is_noop(self):
        _production_safety_check(
            _settings(app_env="development", cors_allow_origins="")
        )


def _make_probe_app(settings: Settings) -> FastAPI:
    """Minimal app with the same CORSMiddleware kwargs as app.main."""
    app = FastAPI()
    app.add_middleware(CORSMiddleware, **build_cors_kwargs(settings))

    @app.get("/probe")
    def probe():
        return {"ok": True}

    return app


class TestLiveMiddleware:
    def test_allowed_origin_echoed_with_credentials(self):
        client = TestClient(_make_probe_app(_settings(cors_allow_origins="https://a.com")))
        r = client.get("/probe", headers={"Origin": "https://a.com"})
        assert r.status_code == 200
        assert r.headers["access-control-allow-origin"] == "https://a.com"
        assert r.headers["access-control-allow-credentials"] == "true"

    def test_disallowed_origin_gets_no_cors_approval(self):
        client = TestClient(_make_probe_app(_settings(cors_allow_origins="https://a.com")))
        r = client.get("/probe", headers={"Origin": "https://evil.example"})
        assert "access-control-allow-origin" not in r.headers

    def test_preflight_approved_for_allowed_origin(self):
        client = TestClient(_make_probe_app(_settings(cors_allow_origins="https://a.com")))
        r = client.options(
            "/probe",
            headers={
                "Origin": "https://a.com",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert r.status_code == 200
        assert r.headers["access-control-allow-origin"] == "https://a.com"

    def test_preflight_rejected_for_disallowed_origin(self):
        client = TestClient(_make_probe_app(_settings(cors_allow_origins="https://a.com")))
        r = client.options(
            "/probe",
            headers={
                "Origin": "https://evil.example",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert r.status_code == 400

    def test_dev_permissive_echo_allows_any_origin(self):
        client = TestClient(
            _make_probe_app(_settings(app_env="development", cors_allow_origins=""))
        )
        r = client.get("/probe", headers={"Origin": "http://127.0.0.1:5173"})
        assert r.status_code == 200
        assert r.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
        assert r.headers["access-control-allow-credentials"] == "true"
