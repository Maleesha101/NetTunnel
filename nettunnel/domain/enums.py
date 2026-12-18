"""Domain enums for NetTunnel."""

from enum import StrEnum


class EngineType(StrEnum):
    """Supported proxy engine types."""

    V2RAY = "v2ray"
    XRAY = "xray"


class ConnectionMode(StrEnum):
    """Proxy connection modes."""

    APPLICATION = "application"
    TUN = "tun"


class ProviderStatus(StrEnum):
    """Provider catalogue status."""

    ACTIVE = "active"
    ARCHIVED = "archived"


class PackageStatus(StrEnum):
    """Package catalogue status."""

    ACTIVE = "active"
    ARCHIVED = "archived"


class ProxyProtocol(StrEnum):
    """Proxy connection protocols."""

    VMESS = "vmess"
    VLESS = "vless"
    TROJAN = "trojan"


class TrafficDirection(StrEnum):
    """Network traffic direction."""

    UPLOAD = "upload"
    DOWNLOAD = "download"

