"""Runtime configuration, read from environment variables."""

from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from kosha_domain.signing import MIN_KEY_BYTES


class Settings(BaseSettings):
    """Process-level settings shared by every deployment target.

    `HOST` defaults to loopback; container images set `HOST=0.0.0.0`.
    `PORT` matches what the Lambda Web Adapter forwards to.

    Without `DATABASE_URL` the service still starts and answers liveness, but is not ready
    and answers every data route with `503`.
    """

    model_config = SettingsConfigDict(extra="ignore", frozen=True)

    host: str = "127.0.0.1"
    port: int = 8001
    log_level: Literal["critical", "error", "warning", "info", "debug"] = "info"

    database_url: SecretStr | None = None
    """libpq URL of the login role; it must be a member of `db_role`."""
    db_role: str = "kosha_app"
    """Role every unit of work runs as, so grants and row-level security always apply."""
    db_pool_max_size: int = Field(default=2, ge=1)
    """Per process: Lambda runs one request per instance, so two leaves room for a probe."""
    db_pool_timeout_s: float = Field(default=2.0, gt=0)
    """How long a request waits for a connection before answering `503`."""
    db_statement_timeout_ms: int = Field(default=3_000, gt=0)
    """Server-side cap on any one statement; exceeding it answers `504`."""

    embeddings_base_url: str | None = None
    """OpenAI's API (``https://api.openai.com/v1``) when deployed, the local simulator in the
    stack. Unset, search is full-text only (``retrieval: "full_text"``, not degraded)."""
    openai_api_key: SecretStr | None = None
    """From Secrets Manager when deployed; the simulator accepts any value."""
    embedding_tokens_per_day: int = Field(default=5_000_000, ge=0)
    """The daily cap on tokens embedded, shared with the ingest worker (ops.embedding_spend)."""
    embedding_requests_per_minute: int = Field(default=500, ge=1)
    embedding_tokens_per_minute: int = Field(default=1_000_000, ge=1)
    """The account's limits, rationed per instance (resilience LLD §6 layer 6)."""
    embedding_attempt_cap_s: float = Field(default=0.8, gt=0)
    """One attempt, this long at most, with no waiting out a ``Retry-After``: a query that
    cannot be embedded promptly is searched by words instead (resilience LLD §1, §6)."""
    embedding_search_reserve_s: float = Field(default=1.0, ge=0)
    """Time kept back from the request's budget for the search itself: the embedding gets
    what is left, and none if that is too little."""
    rrf_k: int = Field(default=60, ge=1)
    """Reciprocal rank fusion's constant: each list contributes ``1 / (k + rank)``."""

    pan_keyring_passphrase: SecretStr | None = None
    """Local keyring for PAN unmasking (ADR 0014); KMS replaces it in P6. Unset: `503`."""

    internal_signing_keys: SecretStr | None = None
    """Comma-separated keys the gateway signs requests with, current first (ADR 0013).

    During a rotation it holds the new key and the previous one. Without it, every data
    route answers `401`: the service fails closed.
    """

    @model_validator(mode="after")
    def _an_embeddings_endpoint_needs_a_key(self) -> "Settings":
        if self.embeddings_base_url and self.openai_api_key is None:
            msg = "EMBEDDINGS_BASE_URL is set but OPENAI_API_KEY is not"
            raise ValueError(msg)
        return self

    @field_validator("internal_signing_keys")
    @classmethod
    def _keys_are_long_enough(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None and any(
            len(k.encode()) < MIN_KEY_BYTES for k in _split(value.get_secret_value())
        ):
            msg = f"each internal signing key must be at least {MIN_KEY_BYTES} bytes"
            raise ValueError(msg)
        return value

    def signing_keys(self) -> tuple[bytes, ...]:
        if self.internal_signing_keys is None:
            return ()
        return tuple(k.encode() for k in _split(self.internal_signing_keys.get_secret_value()))


def _split(keys: str) -> list[str]:
    return [k.strip() for k in keys.split(",") if k.strip()]
