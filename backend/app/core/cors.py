"""CORS configuration helpers (Q: open item "CORS in production").

``CORS_ALLOW_ORIGINS`` (comma-separated) selects the origin allowlist:

- **Non-empty** — explicit allowlist; the middleware echoes the matching
  origin in ``Access-Control-Allow-Origin`` (required when
  ``allow_credentials=True``).
- **Empty** — development/test convenience: any origin is echoed via
  regex, so local dev-server and direct-API origins work with
  credentials. Production without an allowlist is rejected at startup
  by ``_production_safety_check`` in ``app.core.config`` (fail-closed).

``'*'`` is never combined with ``allow_credentials=True``: per the CORS
spec the browser rejects a wildcard ``Access-Control-Allow-Origin`` on
credentialed requests, so permissive mode uses an origin echo instead.

Kept as small pure functions so they can be unit-tested in isolation
without touching process environment variables.
"""
from app.core.config import Settings

__all__ = ["parse_cors_origins", "build_cors_kwargs"]


def parse_cors_origins(raw: str) -> list[str]:
    """Parse a comma-separated origin string.

    Trims whitespace, drops empty entries, dedupes while preserving
    first-seen order. ``""`` or comma-only input yields ``[]``.
    """
    origins: list[str] = []
    for part in (raw or "").split(","):
        origin = part.strip()
        if origin and origin not in origins:
            origins.append(origin)
    return origins


def build_cors_kwargs(settings: Settings) -> dict:
    """Build ``CORSMiddleware`` kwargs for the settings.

    Returns kwargs for ``app.add_middleware(CORSMiddleware, **kwargs)``.
    Never returns ``allow_origins=["*"]`` while credentials are enabled.
    """
    origins = parse_cors_origins(settings.cors_allow_origins)
    if origins:
        # Explicit allowlist — origin is echoed, compatible with credentials.
        return {
            "allow_origins": origins,
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"],
        }
    # No allowlist configured: permissive origin echo (dev/test only —
    # production is fail-closed by the config safety check).
    return {
        "allow_origin_regex": ".*",
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
