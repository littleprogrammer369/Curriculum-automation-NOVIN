"""Unit tests for CORS configuration (app/core/cors.py + production guard).

No database required: a minimal ASGI probe app with the same
``CORSMiddleware`` kwargs as ``app.main`` (built via ``build_cors_kwargs``)
is tested in isolation. ``app.main`` and its DB startup events are NOT
imported. ``TestClient`` is used WITHOUT a context manager so no lifespan /
startup events run at all.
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
        assert "allow_origin_regex" not in kwargs

    def test_empty_allowlist_closes_cross_origin(self):
        # Empty allowlist = allow_origins [] (no origin may obtain an
        # Access-Control-Allow-Origin header). No wildcard, no regex.
        kwargs = build_cors_kwargs(_settings(cors_allow_origins=""))
        assert kwargs["allow_origins"] == []
        assert "allow_origin_regex" not in kwargs

    def test_no_wildcard_or_regex_in_any_mode(self):
        for raw in ("", "https://a.com", "https://a.com,https://b.com"):
            kwargs = build_cors_kwargs(_settings(cors_allow_origins=raw))
            assert "*" not in kwargs["allow_origins"]
            assert "allow_origin_regex" not in kwargs

    def test_credentials_disabled(self):
        # Bearer-token auth, no cookie-based consumers: never enable
        # credentialed CORS.
        for raw in ("", "https://a.com"):
            kwargs = build_cors_kwargs(_settings(cors_allow_origins=raw))
            assert kwargs["allow_credentials"] is False


class TestProductionGuard:
    def test_production_with_empty_cors_allowlist_passes(self):
        # Same-origin deployment: production must boot with NO CORS
        # allowlist — an empty allowlist only closes cross-origin access.
        s = _settings(
            app_env="production",
            secret_key="k" * 64,
            db_password="real_password_123",
            app_debug=False,
            cors_allow_origins="",
        )
        _production_safety_check(s)  # must not raise

    def test_production_insecure_defaults_still_fail(self):
        s = _settings(
            app_env="production",
            secret_key="change_me_in_production",
            db_password="change_me_local",
            app_debug=True,
        )
        with pytest.raises(RuntimeError, match="FATAL"):
            _production_safety_check(s)

    def test_dev_env_guard_is_noop(self):
        _production_safety_check(
            _settings(app_env="development", cors_allow_origins="")
        )


def _make_probe_app(settings: Settings) -> FastAPI:
    """Minimal app with the same CORSMiddleware kwargs as app.main.

    Independent ASGI app: imports no app.main, touches no database, and
    TestClient is used without a context manager so no startup events run.
    """
    app = FastAPI()
    app.add_middleware(CORSMiddleware, **build_cors_kwargs(settings))

    @app.get("/probe")
    def probe():
        return {"ok": True}

    return app


class TestLiveMiddleware:
    def test_allowed_origin_gets_cors_headers(self):
        client = TestClient(_make_probe_app(_settings(cors_allow_origins="https://a.com")))
        r = client.get("/probe", headers={"Origin": "https://a.com"})
        assert r.status_code == 200
        assert r.headers["access-control-allow-origin"] == "https://a.com"
        # Bearer-token auth → no credentialed-CORS header:
        assert "access-control-allow-credentials" not in r.headers

    def test_disallowed_origin_gets_no_cors_approval(self):
        client = TestClient(_make_probe_app(_settings(cors_allow_origins="https://a.com")))
        r = client.get("/probe", headers={"Origin": "https://evil.example"})
        assert r.status_code == 200  # the response itself is fine...
        assert "access-control-allow-origin" not in r.headers  # ...but cross-origin is not approved

    def test_empty_allowlist_blocks_any_cross_origin(self):
        # Production-style default: no allowlist → no origin may be
        # approved (same-origin calls never reach CORS anyway).
        client = TestClient(_make_probe_app(_settings(app_env="production", cors_allow_origins="")))
        for origin in ("https://a.com", "http://127.0.0.1:5173"):
            r = client.get("/probe", headers={"Origin": origin})
            assert r.status_code == 200
            assert "access-control-allow-origin" not in r.headers
            assert "access-control-allow-credentials" not in r.headers

    def test_preflight_rejected_for_disallowed_or_unconfigured_origin(self):
        # With no allowlist (or a non-matching origin) the preflight gets
        # no CORS approval → the browser blocks it.
        client = TestClient(_make_probe_app(_settings(cors_allow_origins="")))
        r = client.options(
            "/probe",
            headers={
                "Origin": "https://a.com",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert r.status_code == 400
        assert "access-control-allow-origin" not in r.headers
