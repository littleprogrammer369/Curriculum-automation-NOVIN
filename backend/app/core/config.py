from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_debug: bool = True
    api_prefix: str = "/api/v1"

    # Database
    db_host: str = "localhost"
    db_port: int = 5433
    db_name: str = "barnamehsaz_novin_dev"
    db_user: str = "barnamehsaz"
    db_password: str = "change_me_local"

    # Security
    secret_key: str = "change_me_in_production"
    access_token_expire_minutes: int = 30
    session_timeout_minutes: int = 30
    pass_min_length: int = 8
    password_hash: str = "argon2id"

    # CORS
    # Comma-separated origin allowlist for ACTUAL cross-origin consumers
    # (e.g. a frontend deployed on a different origin than the API).
    # Leave EMPTY for same-origin deployments (Vite dev proxy, reverse
    # proxy on one origin): CORS does not apply to same-origin calls, and
    # an empty allowlist simply blocks every cross-origin request.
    # Only set this when you know which cross-origin origins must reach the API.
    cors_allow_origins: str = ""

    # OTP
    otp_expiry_minutes: int = 15

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


def _seed_guard_check(app_env: str) -> None:
    """Allow demo seeding only in development / test environments.

    Raises ``RuntimeError`` for any other value (production, staging, ...).
    Kept as a small pure function so it can be unit-tested in isolation
    without touching process environment variables.
    """
    if app_env not in ("development", "test"):
        raise RuntimeError(
            f"Seeding is not allowed in app_env={app_env!r} "
            "(only 'development' and 'test' are permitted)"
        )


def _production_safety_check(s: "Settings") -> None:
    """Fail-closed guard: refuse to start in production with insecure defaults.

    If ``app_env`` is ``production`` or ``prod``, the following must all hold:
    - ``secret_key`` must NOT be the placeholder default
    - ``db_password`` must NOT be the placeholder default
    - ``app_debug`` must be ``False``

    NOTE: an empty ``CORS_ALLOW_ORIGINS`` is *not* a violation — the frontend
    in this repo is same-origin (relative ``/api/v1`` + Bearer tokens, no
    cookies), so production may run with no CORS allowlist; that only
    closes cross-origin access. Raises ``RuntimeError`` (fatal, prevents
    startup) on any violation.
    """
    if s.app_env not in ("production", "prod"):
        return
    problems = []
    if s.secret_key == "change_me_in_production":
        problems.append("SECRET_KEY is still the placeholder — set a real 64-char key")
    if s.db_password == "change_me_local":
        problems.append("DB_PASSWORD is still the placeholder — set a real password")
    if s.app_debug:
        problems.append("APP_DEBUG must be false in production")
    if problems:
        raise RuntimeError(
            "FATAL: production configuration is insecure:\n"
            + "\n".join(f"  - {p}" for p in problems)
            + "\nFix the .env file and restart."
        )


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    _production_safety_check(s)
    return s
