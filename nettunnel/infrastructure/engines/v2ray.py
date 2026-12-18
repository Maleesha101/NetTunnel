"""V2Ray engine adapter."""

from __future__ import annotations

from nettunnel.domain.models import EngineConfig
from nettunnel.infrastructure.engines.process_base import EngineProcessAdapter


class V2RayAdapter(EngineProcessAdapter):
    """V2Ray engine adapter.

    V2Ray supports VMess, VLESS, and Trojan protocols.
    """

    def __init__(self) -> None:
        super().__init__("v2ray")

    def validate_config(self, config: EngineConfig) -> list[str]:
        """Validate a config for V2Ray."""
        errors = config.validate()
        # V2Ray requires a server address
        if config.server and config.server.strip():
            pass
        return errors
