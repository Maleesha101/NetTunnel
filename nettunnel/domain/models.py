"""Domain models for NetTunnel.

These models are pure data structures and do not depend on PySide6 or the
database layer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class Provider:
    """A manually maintained mobile provider record."""

    id: str
    name: str
    country: str
    website: str = ""
    support_url: str = ""
    notes: str = ""
    last_reviewed: date | None = None

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("provider.id must not be empty")
        if not self.name:
            raise ValueError("provider.name must not be empty")
        if not self.country:
            raise ValueError("provider.country must not be empty")
        if self.last_reviewed is not None and not isinstance(self.last_reviewed, date):
            raise TypeError("provider.last_reviewed must be a date or None")

    @property
    def status(self) -> str:
        return "active"


@dataclass(frozen=True)
class Package:
    """A manually maintained mobile data package record."""

    id: str
    provider_id: str
    name: str
    price: float | None = None
    currency: str = "LKR"
    quota: float | None = None
    quota_unit: str = "GB"
    validity: str = ""
    included_apps: list[str] = field(default_factory=list)
    fair_use_policy: str = ""
    terms_url: str = ""
    source_url: str = ""
    source_checked_at: date | None = None
    notes: str = ""
    active: bool = True

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("package.id must not be empty")
        if not self.provider_id:
            raise ValueError("package.provider_id must not be empty")
        if not self.name:
            raise ValueError("package.name must not be empty")
        if self.price is not None and self.price < 0:
            raise ValueError("package.price must be non-negative or None")
        if self.quota is not None and self.quota < 0:
            raise ValueError("package.quota must be non-negative or None")
        if self.source_checked_at is not None and not isinstance(
            self.source_checked_at, date
        ):
            raise TypeError("package.source_checked_at must be a date or None")

    @property
    def status(self) -> str:
        return "active" if self.active else "archived"


class EngineConfig:
    """A engine configuration under validation (in-memory, not persisted).

    The constructor performs only type checks; ``validate()`` collects all
    semantic validation errors so callers can report them together.
    """

    SUPPORTED_ENGINES = frozenset({"v2ray", "xray"})
    SUPPORTED_PROTOCOLS = frozenset({"vmess", "vless", "trojan"})

    def __init__(
        self,
        engine_type: str,
        server: str,
        port: int,
        users: dict[str, dict[str, str]] | None = None,
        protocol: str = "vmess",
    ) -> None:
        if not isinstance(engine_type, str):
            raise TypeError("engine_type must be a string")
        if not isinstance(server, str):
            raise TypeError("server must be a string")
        if not isinstance(port, int):
            raise TypeError("port must be an integer")
        self.engine_type = engine_type
        self.server = server
        self.port = port
        self.users = users or {}
        self.protocol = protocol

    def validate(self) -> list[str]:
        """Return a list of validation errors (empty when valid)."""
        errors: list[str] = []
        if self.engine_type not in self.SUPPORTED_ENGINES:
            errors.append(f"unsupported engine type: {self.engine_type!r}")
        if not self.server:
            errors.append("server must not be empty")
        if not (1 <= self.port <= 65535):
            errors.append("port must be an integer between 1 and 65535")
        for username, credentials in self.users.items():
            if not username:
                errors.append("usernames must not be empty")
            if not isinstance(credentials, dict):
                errors.append(f"credentials for {username!r} must be an object")
        if self.protocol not in self.SUPPORTED_PROTOCOLS:
            errors.append(f"unsupported protocol: {self.protocol!r}")
        return errors


@dataclass(frozen=True)
class ConnectionSession:
    """A proxy connection session."""

    engine: str
    mode: str
    profile_id: str
    status: str
    pid: int | None = None
    started_at: str | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if self.status not in {"DISCONNECTED", "CONNECTING", "CONNECTED", "FAILED", "STOPPING"}:
            raise ValueError(f"invalid connection status: {self.status!r}")


def redact(value: str) -> str:
    """Redact secrets from a string (no-op placeholder for now)."""
    return value
