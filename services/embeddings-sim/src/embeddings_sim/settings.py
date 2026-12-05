"""Runtime configuration, read from environment variables."""

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

RECORDINGS = Path(__file__).parent / "recordings"


class Settings(BaseSettings):
    """``HOST`` defaults to loopback; container images set ``HOST=0.0.0.0``.
    ``CHAOS_ADMIN_ENABLED`` mounts the ``/admin/chaos`` knobs; off unless asked for, and never
    on Lambda, as for screening-sim."""

    model_config = SettingsConfigDict(extra="ignore", frozen=True)

    host: str = "127.0.0.1"
    port: int = 8003
    log_level: Literal["critical", "error", "warning", "info", "debug"] = "info"
    recordings_dir: Path = RECORDINGS
    chaos_admin_enabled: bool = False
    aws_lambda_function_name: str | None = None
