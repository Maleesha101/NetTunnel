"""Xray engine adapter."""

from __future__ import annotations

from nettunnel.domain.models import EngineConfig
from nettunnel.infrastructure.engines.process_base import EngineProcessAdapter


class XrayAdapter(EngineProcessAdapter):
    """Xray engine adapter.

    Xray supports VMess, VLESS, and Trojan protocols.
    """

    def __init__(self) -> None:
        super().__init__("xray")

    def validate_config(self, config: EngineConfig) -> list[str]:
        """Validate a config for Xray."""
        errors = config.validate()
        return errors
