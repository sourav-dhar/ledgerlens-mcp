"""Runtime configuration, read from environment variables."""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Process-level settings shared by every deployment target.

    `HOST` defaults to loopback; container images set `HOST=0.0.0.0`.
    `PORT` matches what the Lambda Web Adapter forwards to.
    `CHAOS_ADMIN_ENABLED` mounts the `/admin/chaos` knobs that make this vendor fail on demand.
    It is off by default so a deployed simulator never misbehaves unless someone asked it to.
    """

    model_config = SettingsConfigDict(extra="ignore", frozen=True)

    host: str = "127.0.0.1"
    port: int = 8002
    log_level: Literal["critical", "error", "warning", "info", "debug"] = "info"
    chaos_admin_enabled: bool = False
    # Set by the Lambda runtime itself; its presence is how the service knows it is deployed.
    aws_lambda_function_name: str | None = None
