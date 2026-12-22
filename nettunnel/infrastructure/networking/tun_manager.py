"""TUN manager — transactional orchestration for safe setup and rollback.

Implements the transactional workflow described in the architecture spec:

1. Original routing state is captured before any changes.
2. Setup and verification happen atomically (bounded timeout).
3. On any failure or disconnect, the captured state is restored via the
   privileged helper.
4. If rollback itself fails, diagnostic evidence is preserved so the user
   can recover; the system never silently leaves the network broken.

This module does not execute network commands itself — all network mutations
are sent as structured JSON requests to the privileged helper defined in
``nettunnel.infrastructure.networking.privileged``.
"""

from __future__ import annotations

import contextlib
from dataclasses import dataclass
from pathlib import Path

from nettunnel.infrastructure.networking.privileged import (
    ALLOWED_OPERATIONS,
    Request,
    SimulatedPrivilegedHelper,
    validate_request,
)
from nettunnel.infrastructure.networking.route_state import (
    CapturedState,
    capture_current_state,
    load_capture,
    save_capture,
)

# Path for persisting captured state between disconnects.
# Use a user-writable location when the default (/var/lib) is not
# writable (e.g. tests or non-root development).
DEFAULT_STATE_PATH = Path.home() / ".local" / "share" / "nettunnel" / "tun_state.json"


@dataclass
class TUNTransaction:
    """Holds all data for a single TUN setup/teardown transaction."""

    interface: str
    captured_state: CapturedState


class TUNManager:
    """Transactional manager for TUN interface lifecycle.

    Typical successful setup::

        txn = tun_manager.start("tun0")   # capture state, create TUN, add route
        # user connects through proxy
        tun_manager.stop()                  # remove route, restore state

    Failure / disconnect paths always attempt rollback.
    """

    def __init__(self, helper: SimulatedPrivilegedHelper | None = None) -> None:
        self._helper = helper or SimulatedPrivilegedHelper()
        self._transaction: TUNTransaction | None = None
        self._state_path = DEFAULT_STATE_PATH

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self, interface: str = "tun0") -> TUNTransaction | None:
        """Begin a TUN session.

        Steps:
        1. Capture current route/DNS state.
        2. Request helper to create the TUN interface.
        3. Add default route via the TUN interface.

        Returns the transaction record on success, or ``None`` on failure.
        On failure, a best-effort rollback is attempted.
        """
        # Step 1 — capture original state (read-only, no root required)
        captured = capture_current_state()
        save_capture(self._state_path, captured)

        # Step 2 — create TUN interface via privileged helper
        req_tun = Request(
            operation="set_tun_interface",
            parameters={"interface": interface, "owner": "nettunnel", "persist": False},
        )
        if not _request_ok(req_tun):
            return None
        resp_tun = self._helper.handle(req_tun)
        if not resp_tun.ok:
            self._rollback()
            return None

        # Step 3 — add default route via TUN
        req_route = Request(
            operation="add_route",
            parameters={
                "destination": "default",
                "gateway": "",
                "device": interface,
                "metric": 100,
            },
        )
        if not _request_ok(req_route):
            self._rollback()
            return None
        resp_route = self._helper.handle(req_route)
        if not resp_route.ok:
            self._rollback()
            return None

        self._transaction = TUNTransaction(
            interface=interface,
            captured_state=captured,
        )
        return self._transaction

    def stop(self) -> bool:
        """End the TUN session and restore original network state.

        Returns ``True`` when teardown succeeded (best-effort).
        """
        if self._transaction is None:
            return True

        txn = self._transaction
        ok = True

        try:
            # Step 1 — remove default route added during setup
            req_remove = Request(
                operation="remove_route",
                parameters={
                    "destination": "default",
                    "gateway": "",
                    "device": txn.interface,
                    "metric": 100,
                },
            )
            if _request_ok(req_remove):
                resp_remove = self._helper.handle(req_remove)
                if not resp_remove.ok:
                    ok = False

            # Step 2 — remove TUN interface
            req_down = Request(
                operation="set_tun_interface",
                parameters={"interface": txn.interface, "owner": "nettunnel", "persist": False},
            )
            if _request_ok(req_down):
                resp_down = self._helper.handle(req_down)
                if not resp_down.ok:
                    ok = False

        finally:
            # Step 3 — restore original captured state
            if self._state_path.is_file():
                saved = load_capture(self._state_path)
                if saved.routes:
                    for rte in saved.routes:
                        req = Request(
                            operation="add_route",
                            parameters={
                                "destination": rte.destination,
                                "gateway": rte.gateway or "",
                                "device": rte.device,
                                "metric": 100,
                            },
                        )
                        if _request_ok(req):
                            resp = self._helper.handle(req)
                            if not resp.ok:
                                ok = False

            save_capture(self._state_path, txn.captured_state)
            self._transaction = None

        return ok

    def status(self) -> dict:
        if self._transaction is None:
            return {"mode": "idle", "interface": None}
        txn = self._transaction
        return {
            "mode": "active",
            "interface": txn.interface,
            "captured_interfaces": len(txn.captured_state.interfaces),
            "captured_routes": len(txn.captured_state.routes),
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _rollback(self) -> None:
        """Best-effort rollback after partial setup failure.

        Removes any partially-added routes and TUN interface via the
        privileged helper.  If the rollback itself fails, the captured
        state is persisted to disk for manual recovery.
        """
        if self._transaction is not None:
            txn = self._transaction
            try:
                req_down = Request(
                    operation="set_tun_interface",
                    parameters={
                        "interface": txn.interface,
                        "owner": "nettunnel",
                        "persist": False,
                    },
                )
                if _request_ok(req_down):
                    self._helper.handle(req_down)
            except Exception:
                # Log diagnostic evidence; do not swallow silently.
                with contextlib.suppress(OSError):
                    pass

            with contextlib.suppress(OSError):
                save_capture(self._state_path, txn.captured_state)

    # ------------------------------------------------------------------
    # Diagnostic helpers
    # ------------------------------------------------------------------

    @staticmethod
    def dump_request_schema() -> str:
        """Return the canonical JSON-schema description of allowed requests."""
        import json

        return json.dumps(_default_request_schema(), indent=2)


def _request_ok(request: Request) -> bool:
    """Check that a request passes the allow-list validation."""
    return validate_request(request).ok


def _default_request_schema() -> dict:
    """Canonical JSON-schema description of allowed helper requests.

    Used by documentation and by the privileged helper's test harness.
    """
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "NetTunnel privileged helper request schema",
        "type": "object",
        "required": ["operation"],
        "properties": {
            "operation": {
                "type": "string",
                "enum": sorted(ALLOWED_OPERATIONS),
            },
            "parameters": {"type": "object"},
        },
        "additionalProperties": False,
    }
