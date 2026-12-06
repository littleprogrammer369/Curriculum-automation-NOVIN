"""CORS configuration helpers.

``CORS_ALLOW_ORIGINS`` (comma-separated) is the **only** CORS knob. The
frontend in this repo is same-origin by design: relative ``/api/v1`` calls
plus Bearer-token auth (``credentials: "same-origin"`` in the browser
client, no cookie-based auth anywhere). Therefore:

- **Empty allowlist** — the default and the correct configuration for
  same-origin deployments (Vite dev proxy, reverse proxy on one origin).
  No cross-origin request can obtain an ``Access-Control-Allow-Origin``
  header, so cross-origin access is closed. The app starts normally.
- **Non-empty allowlist** — only needed when an *actual* cross-origin
  consumer is deployed elsewhere. Only the explicitly listed origins are
  allowed; no wildcard, no broad regex fallback.

``allow_credentials`` is always ``False``: authentication is Bearer-token
based, so credentialed CORS (cookies) is unnecessary.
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

    - Non-empty ``CORS_ALLOW_ORIGINS`` → exactly those origins; any other
      origin receives no CORS approval (browser blocks the response).
    - Empty → ``allow_origins=[]``: no origin is allowed cross-origin.
      Same-origin requests are unaffected (CORS does not apply to
      same-origin calls).
    - ``allow_credentials`` is always ``False`` (Bearer-token auth, no
      cookies).
    """
    return {
        "allow_origins": parse_cors_origins(settings.cors_allow_origins),
        "allow_credentials": False,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
