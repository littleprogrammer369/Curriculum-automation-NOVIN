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
  allowed. Every entry must be a valid absolute ``http(s)`` origin
  (``scheme://host[:port]``): no ``*``, no wildcard subdomains, no
  path/query/fragment/userinfo, no other scheme. Invalid entries raise
  ``ValueError`` at startup.

``allow_credentials`` is always ``False``: authentication is Bearer-token
based, so credentialed CORS (cookies) is unnecessary.
"""
from urllib.parse import urlsplit

from app.core.config import Settings

__all__ = ["parse_cors_origins", "build_cors_kwargs"]


def _origin_validation_error(origin: str) -> str | None:
    """Return a short error description for an invalid origin, else ``None``.

    The description intentionally does NOT contain the offending value or
    any environment details — config values may carry secrets, so error
    messages stay value-free.
    """
    if "*" in origin:
        return "wildcard origins are not allowed"
    parsed = urlsplit(origin)
    if parsed.scheme not in ("http", "https"):
        return "scheme must be http or https"
    if not parsed.hostname:
        return "host is required"
    if parsed.username or parsed.password:
        return "userinfo is not allowed"
    if parsed.path or parsed.query or parsed.fragment:
        return "path, query, and fragment are not allowed"
    return None


def parse_cors_origins(raw: str) -> list[str]:
    """Parse a comma-separated origin string.

    Trims whitespace, drops empty entries, dedupes while preserving
    first-seen order. ``""`` or comma-only input yields ``[]`` (cross-origin
    access closed).

    Each non-empty entry must be a valid absolute origin of the form
    ``scheme://host[:port]`` (http/https only). Wildcards (``*`` whole or
    in subdomains), paths, queries, fragments, userinfos, and any scheme
    other than http/https raise ``ValueError`` — the message names the
    offending entry only by position and never echoes its value.
    """
    origins: list[str] = []
    for index, part in enumerate((raw or "").split(","), start=1):
        origin = part.strip()
        if not origin:
            continue
        error = _origin_validation_error(origin)
        if error is not None:
            raise ValueError(
                f"CORS_ALLOW_ORIGINS entry #{index} is invalid: {error} "
                "(entries must be absolute http(s) origins: scheme://host[:port])"
            )
        if origin not in origins:
            origins.append(origin)
    return origins


def build_cors_kwargs(settings: Settings) -> dict:
    """Build ``CORSMiddleware`` kwargs for the settings.

    Returns kwargs for ``app.add_middleware(CORSMiddleware, **kwargs)``.

    - Non-empty ``CORS_ALLOW_ORIGINS`` → exactly those validated origins;
      any other origin receives no CORS approval (browser blocks the
      response).
    - Empty → ``allow_origins=[]``: no origin is allowed cross-origin.
      Same-origin requests are unaffected (CORS does not apply to
      same-origin calls).
    - ``allow_credentials`` is always ``False`` (Bearer-token auth, no
      cookies).
    - Invalid entries (wildcards, non-origin URLs, ...) raise
      ``ValueError`` before any middleware is built.
    """
    return {
        "allow_origins": parse_cors_origins(settings.cors_allow_origins),
        "allow_credentials": False,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
