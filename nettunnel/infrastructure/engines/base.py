"""Engine adapter interface and binary detection.

Defines the common contract that V2Ray and Xray adapters must implement.
The interface is engine-agnostic; each adapter is responsible for
detecting the binary, reporting its version, validating configuration,
and starting/stopping the process.
"""

from __future__ import annotations

from pathlib import Path


class EngineAdapter:
    """Common interface for all proxy engine adapters.

    Each adapter bridges the application logic to a specific external
    engine binary (V2Ray or Xray).
    """

    def detect(self) -> bool:
        """Detect whether the engine binary is available on PATH.

        Returns True if the binary exists and is executable.
        """
        raise NotImplementedError

    def version(self) -> str | None:
        """Return the engine binary version string, or None if undetectable."""
        raise NotImplementedError

    def validate_config(self, config) -> list[str]:
        """Validate an engine-specific configuration object.

        Return a list of error messages; empty when the config is valid.
        """
        raise NotImplementedError

    def start(self, config, mode: str = "application") -> bool:
        """Start the engine process with the given configuration.

        Returns True if the process started successfully.
        """
        raise NotImplementedError

    def stop(self) -> bool:
        """Stop the engine process gracefully.

        Returns True if the process stopped.
        """
        raise NotImplementedError

    def status(self) -> dict:
        """Return current engine process state information.

        Typical keys: is_running, pid, uptime, exit_code.
        """
        raise NotImplementedError

    def read_logs(self, tail: int = 50) -> list[str]:
        """Read recent engine output/log lines (last ``tail`` entries)."""
        raise NotImplementedError


class EngineDetectionError(RuntimeError):
    """Raised when an engine binary cannot be found or inspected."""


def find_binary(name: str) -> Path | None:
    """Search for a binary on the system PATH.

    Returns the absolute Path if found, or None.
    """
    from shutil import which
    found = which(name)
    if found is None:
        return None
    return Path(found)
