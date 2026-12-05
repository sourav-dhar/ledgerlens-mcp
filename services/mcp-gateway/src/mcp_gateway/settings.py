"""Runtime configuration, read from environment variables. Every timeout is explicit."""

from typing import Literal

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from kosha_domain.signing import MIN_KEY_BYTES
from mcp_gateway.auth.scopes import Role


class Settings(BaseSettings):
    """Process-level settings.

    `HOST` defaults to loopback; container images set `HOST=0.0.0.0`.
    `PORT` matches what the Lambda Web Adapter forwards to.

    Without `INTERNAL_SIGNING_KEY` the gateway still starts and reports its own health, but
    every tool that needs core-api answers `dependency_unavailable`.
    """

    # A rejected value must not be echoed: the startup error of a bad key would carry the key.
    model_config = SettingsConfigDict(extra="ignore", frozen=True, hide_input_in_errors=True)

    host: str = "127.0.0.1"
    port: int = 8000
    log_level: Literal["critical", "error", "warning", "info", "debug"] = "info"
    mcp_path: str = "/mcp"

    core_api_url: str = "http://127.0.0.1:8001"
    core_api_connect_timeout_s: float = Field(default=1.0, gt=0)
    core_api_timeout_s: float = Field(default=4.0, gt=0)
    """The HTTP client's own read, write and pool timeout: a backstop behind the policy's
    per-attempt caps, which are what normally end a slow call."""

    core_api_retry_base_s: float = Field(default=0.1, ge=0)
    core_api_retry_cap_s: float = Field(default=2.0, ge=0)
    """Full jitter: the pause before retry n is uniform up to min(cap, base * 2^n)."""
    core_api_read_attempt_cap_s: float = Field(default=2.0, gt=0)
    core_api_read_attempts: int = Field(default=3, ge=1)
    """Attempts per read, counting the first (resilience LLD §1)."""
    core_api_read_bulkhead: int = Field(default=32, ge=1)
    core_api_write_attempt_cap_s: float = Field(default=4.0, gt=0)
    core_api_write_attempts: int = Field(default=2, ge=1)
    """A write is retried only with its original ``Idempotency-Key``."""
    core_api_write_bulkhead: int = Field(default=16, ge=1)
    core_api_breaker_window: int = Field(default=20, ge=1)
    core_api_breaker_failure_threshold: float = Field(default=0.5, gt=0, le=1)
    core_api_breaker_open_for_s: float = Field(default=15.0, gt=0)
    screening_sim_url: str = "http://127.0.0.1:8002"
    screening_connect_timeout_s: float = Field(default=1.0, gt=0)
    screening_timeout_s: float = Field(default=2.0, gt=0)
    """The HTTP client's own read, write and pool timeout: a backstop behind the policy's
    per-attempt cap, which is what normally ends a slow call."""
    screening_retry_base_s: float = Field(default=0.1, ge=0)
    screening_retry_cap_s: float = Field(default=2.0, ge=0)
    screening_attempt_cap_s: float = Field(default=1.5, gt=0)
    screening_attempts: int = Field(default=2, ge=1)
    """Attempts per screening, counting the first (resilience LLD §1)."""
    screening_bulkhead: int = Field(default=8, ge=1)
    screening_breaker_window: int = Field(default=10, ge=1)
    screening_breaker_failure_threshold: float = Field(default=0.5, gt=0, le=1)
    screening_breaker_open_for_s: float = Field(default=30.0, gt=0)
    screening_rate_per_s: float = Field(default=5.0, gt=0)
    screening_burst: int = Field(default=5, ge=1)
    """The outbound quota toward the vendor (resilience LLD §6 layer 6): requests refilled per
    second, and held at most. A call over it is deferred, never queued."""
    breaker_override_table: str | None = None
    """The DynamoDB table of ``breaker#<dependency>`` flags; the rate-limit table when unset."""
    breaker_override_ttl_s: float = Field(default=5.0, gt=0)
    """How long the operator's force-open flag is cached (ADR 0006)."""

    audit_timeout_s: float = Field(default=1.0, gt=0)
    """The most a tool call waits for its audit record to be written; a miss is logged, never
    an error for the caller (security LLD §5)."""

    internal_signing_key: SecretStr | None = None
    """The key requests to core-api are signed with (ADR 0013): core-api's current key."""
    cursor_keys: SecretStr | None = None
    """Comma-separated keys that sign pagination cursors, current first (LLD §5)."""

    jwt_issuer: str | None = None
    """The identity provider's issuer URL (Cognito: the user pool's), checked against ``iss``."""
    jwt_jwks_uri: str | None = None
    """Where the issuer publishes its signing keys; fetched over HTTPS and cached."""
    jwt_allow_insecure_jwks: bool = False
    """LOCAL USE ONLY: accept a plain-http ``JWT_JWKS_URI``. The compose end-to-end stack
    fetches its keys from the test process over http; a deployment never sets this, because
    keys fetched over http can be swapped by anyone on the path."""
    jwt_audience: str | None = None
    """Required ``aud`` of access tokens. Unset for Cognito access tokens, which carry none
    unless resource binding is enabled (ADR 0018)."""
    jwks_refresh_interval_s: float = Field(default=30.0, ge=0)
    """At most one key-set fetch per interval, however many unknown ``kid`` values arrive."""
    public_url: AnyHttpUrl | None = None
    """The gateway's public base URL: the resource identifier in the Protected Resource
    Metadata and the ``WWW-Authenticate`` challenge (RFC 9728)."""

    rate_limit_table: str | None = None
    """The DynamoDB table holding the buckets, shared by every instance. Unset, each instance
    limits by itself. The region, credentials and (locally) endpoint come from the standard
    ``AWS_*`` environment variables."""
    max_in_flight: int = Field(default=64, ge=1)
    """MCP requests one instance answers at once; the next is shed with `503` (load shedding)."""
    principal_per_minute: int = Field(default=60, ge=1)
    principal_burst: int = Field(default=20, ge=1)
    """Each verified principal's fair share: tokens refilled per minute, and held at most."""
    client_per_minute: int = Field(default=300, ge=1)
    client_burst: int = Field(default=100, ge=1)
    """The ceiling of everyone acting through one OAuth client."""

    chaos_enabled: bool = False
    """Honour signed fault-injection headers (resilience LLD §9). Off unless a demo or a
    resilience test turns it on; a disabled gateway has no chaos stage and wraps nothing."""
    chaos_key: SecretStr | None = None
    """The key chaos headers are signed with; without one every header is ignored. Unset, or
    at least 32 bytes: an empty value stops startup even with chaos disabled, so compose and
    IaC must omit the variable rather than leave it empty."""
    chaos_operator_clients: str = ""
    """Comma-separated OAuth client IDs whose verified calls may arm a fault."""

    machine_client_roles: dict[str, Role] = {}
    """Role of each service client that authenticates with client credentials (ADR 0016),
    as JSON: `{"e2e-runner": "demo_readonly"}`."""

    @model_validator(mode="after")
    def _identity_provider_is_all_or_nothing(self) -> "Settings":
        given = [self.jwt_issuer, self.jwt_jwks_uri, self.public_url]
        if any(item is not None for item in given) and not all(item is not None for item in given):
            msg = "jwt_issuer, jwt_jwks_uri and public_url must be set together or not at all"
            raise ValueError(msg)
        insecure = self.jwt_jwks_uri is not None and not self.jwt_jwks_uri.startswith("https://")
        if insecure and not self.jwt_allow_insecure_jwks:
            msg = "jwt_jwks_uri must use https"
            raise ValueError(msg)
        return self

    @field_validator("internal_signing_key", "cursor_keys")
    @classmethod
    def _keys_are_long_enough(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None and any(
            len(key.encode()) < MIN_KEY_BYTES for key in split_keys(value.get_secret_value())
        ):
            msg = f"each key must be at least {MIN_KEY_BYTES} bytes"
            raise ValueError(msg)
        return value

    @field_validator("chaos_key")
    @classmethod
    def _chaos_key_is_one_long_key(cls, value: SecretStr | None) -> SecretStr | None:
        """The whole value is the key: no list, no trimming, and nothing short, so an empty
        ``CHAOS_KEY=`` stops the gateway starting instead of letting anyone sign."""
        if value is not None and len(value.get_secret_value().encode()) < MIN_KEY_BYTES:
            msg = f"the chaos key must be at least {MIN_KEY_BYTES} bytes"
            raise ValueError(msg)
        return value


def split_keys(keys: str) -> list[str]:
    """A comma-separated key list, current key first."""
    return [key.strip() for key in keys.split(",") if key.strip()]
