"""Profile service: import, validate, and store proxy profiles."""

from __future__ import annotations

from pathlib import Path

from nettunnel.domain.models import EngineConfig


class ProfileService:
    """Handles proxy profile import, validation, and secure storage."""

    def __init__(self, profiles_dir: str) -> None:
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(parents=True, exist_ok=True)

    def import_profile(self, engine_type: str, config: EngineConfig) -> EngineConfig:
        """Validate and prepare a profile for storage.

        Does not modify the configuration before validation.
        Returns the validated config.
        """
        errors = config.validate()
        if errors:
            raise ValueError("; ".join(errors))
        return config

    def store_profile(self, profile_id: str, config: EngineConfig) -> None:
        """Persist a validated profile with restrictive permissions."""
        profile_path = self.profiles_dir / f"{profile_id}.json"
        profile_path.write_text(
            _config_to_json(config), encoding="utf-8"
        )
        profile_path.chmod(0o600)

    def load_profile(self, profile_id: str) -> EngineConfig | None:
        """Load a stored profile by id."""
        profile_path = self.profiles_dir / f"{profile_id}.json"
        if not profile_path.exists():
            return None
        return _config_from_json(profile_path.read_text(encoding="utf-8"))

    def list_profiles(self) -> list[str]:
        """List stored profile ids."""
        return sorted(p.stem for p in self.profiles_dir.glob("*.json"))

    def delete_profile(self, profile_id: str) -> None:
        profile_path = self.profiles_dir / f"{profile_id}.json"
        if profile_path.exists():
            profile_path.unlink()

    def export_profile(self, profile_id: str) -> str | None:
        """Export a profile's JSON content."""
        profile_path = self.profiles_dir / f"{profile_id}.json"
        if not profile_path.exists():
            return None
        return profile_path.read_text(encoding="utf-8")


def _config_to_json(config: EngineConfig) -> str:
    import json
    return json.dumps(
        {
            "engine_type": config.engine_type,
            "server": config.server,
            "port": config.port,
            "users": config.users,
            "protocol": config.protocol,
        },
        indent=2,
    )


def _config_from_json(text: str) -> EngineConfig:
    import json
    data = json.loads(text)
    return EngineConfig(
        engine_type=data["engine_type"],
        server=data["server"],
        port=data["port"],
        users=data.get("users"),
        protocol=data.get("protocol", "vmess"),
    )
