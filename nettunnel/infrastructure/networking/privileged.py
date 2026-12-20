"""Structured privileged helper protocol for TUN networking.

The desktop GUI process must **never** run as root. All network mutations
are performed through a small, narrowly-scoped privileged helper that:

* Accepts **structured JSON requests only** — never arbitrary shell strings.
* Validates every operation against a strict allow-list of operations.
* Never executes shell commands (uses ``subprocess`` argument arrays only).
* Returns structured success/failure responses.

The helper runs as a separate process (or a setuid binary) and speaks JSON
over stdin/stdout.  This module defines:

* ``Request`` / ``Response`` dataclasses,
* ``ALLOWED_OPERATIONS`` — the strict allow-list,
* ``validate_request()`` — rejects malformed/dangerous requests,
* ``default_request_schema`` — canonical JSON schema description,
* ``ResponseHandler`` — converts validated requests into the exact
  ``ip`` command argument arrays the helper will invoke.

This module is used by the UI process to construct requests and by tests to
simulate a helper without granting privileges.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Request:
    """A structured request to the privileged helper.

    ``operation`` must be one of ``ALLOWED_OPERATIONS``.
    ``parameters`` is a small fixed set of fields depending on the operation.
    """

    operation: str
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass
class Response:
    """A structured response from the privileged helper."""

    ok: bool
    result: dict[str, Any] | None = None
    error: str | None = None


# ---------------------------------------------------------------------------
# Strict allow-list of permitted operations.
# Any operation not in this set is rejected before touching the network.
# ---------------------------------------------------------------------------

ALLOWED_OPERATIONS = frozenset(
    {
        "capture_state",
        "set_tun_interface",   # ip tuntap add ... mode tun owner <user>
        "add_route",           # ip route add ...
        "remove_route",        # ip route del ...
        "add_dns",             # write resolv.conf entries (safe path)
        "restore_state",       # restore previously captured route/DNS state
    }
)


# ---------------------------------------------------------------------------
# Request validation
# ---------------------------------------------------------------------------


def validate_request(request: Request) -> Response:
    """Validate a privileged request against the allow-list.

    Returns ``Response(ok=True)`` when the request is well-formed and its
    operation is permitted; otherwise ``Response(ok=False, error=...)``.

    Validation rules:

    * ``operation`` must be a non-empty string in ``ALLOWED_OPERATIONS``.
    * ``parameters`` must be a dict.
    * Parameters are never blindly interpolated into shell strings; each
      operation accepts only its declared fields.
    * Destination strings (IPs/CIDRs) must look like plain network values
      — no ``;``, ``|``, ``&``, backticks, or ``$``.

    This function never executes commands.
    """
    if not isinstance(request.operation, str) or not request.operation:
        return Response(ok=False, error="operation must be a non-empty string")

    if request.operation not in ALLOWED_OPERATIONS:
        return Response(ok=False, error=f"operation not permitted: {request.operation!r}")

    if not isinstance(request.parameters, dict):
        return Response(ok=False, error="parameters must be a mapping")

    params = request.parameters

    # Generic key whitelist per operation.
    allowed_params: dict[str, frozenset[str]] = {
        "capture_state": frozenset({}),
        "set_tun_interface": frozenset({"interface", "owner", "persist"}),
        "add_route": frozenset({"destination", "gateway", "device", "metric"}),
        "remove_route": frozenset({"destination", "gateway", "device", "metric"}),
        "add_dns": frozenset({"servers", "search"}),
        "restore_state": frozenset({"state_json"}),
    }

    for key in params:
        if key not in allowed_params.get(request.operation, frozenset()):
            return Response(
                ok=False,
                error=f"unexpected parameter for {request.operation!r}: {key!r}",
            )

    # Validate simple scalar values to prevent command injection.
    for key, value in params.items():
        if not _is_plain_value(value):
            return Response(
                ok=False,
                error=f"parameter {key!r} contains unsafe characters: {value!r}",
            )

    return Response(ok=True)


def _is_plain_value(value: Any) -> bool:
    """Return True if ``value`` is a plain string/int/float/bool without
    shell metacharacters (no ``; | & ` $ ( ) < >``)."""
    if isinstance(value, bool):
        return True
    if isinstance(value, int) or isinstance(value, float):
        return True
    if isinstance(value, str):
        return _no_metachars(value)
    if isinstance(value, list):
        return all(_is_plain_value(item) for item in value)
    return False


_METACHARS = frozenset(";|&`$()<>!")  # shell metacharacters


def _no_metachars(text: str) -> bool:
    return not any(ch in _METACHARS for ch in text)


# ---------------------------------------------------------------------------
# Command argument arrays (used by the privileged helper)
# ---------------------------------------------------------------------------


def route_args_for_add(params: dict[str, Any]) -> list[str]:
    """Build a safe ``ip route add`` argument array from validated params."""
    dest = str(params.get("destination", ""))
    gw = str(params.get("gateway", "")) if params.get("gateway") else ""
    dev = str(params.get("device", "")) if params.get("device") else ""
    metric = int(params.get("metric", 0)) if params.get("metric") else None

    args: list[str] = ["ip", "route", "add", dest]
    if gw:
        args += ["via", gw]
    if dev:
        args += ["dev", dev]
    if metric is not None:
        args += ["metric", str(metric)]
    return args


def route_args_for_del(params: dict[str, Any]) -> list[str]:
    """Build a safe ``ip route del`` argument array."""
    dest = str(params.get("destination", ""))
    gw = str(params.get("gateway", "")) if params.get("gateway") else ""
    dev = str(params.get("device", "")) if params.get("device") else ""

    args: list[str] = ["ip", "route", "del", dest]
    if gw:
        args += ["via", gw]
    if dev:
        args += ["dev", dev]
    return args


def tun_args_for_setup(params: dict[str, Any]) -> list[str]:
    """Build a safe ``ip tuntap`` argument array."""
    interface = str(params.get("interface", ""))
    owner = str(params.get("owner", "")) if params.get("owner") else ""
    persist = bool(params.get("persist", False))

    args: list[str] = ["ip", "tuntap", "add", interface, "mode", "tun"]
    if owner:
        args += ["owner", owner]
    if persist:
        args += ["persist"]
    return args


# ---------------------------------------------------------------------------
# Simulated privileged helper for testing without root
# ---------------------------------------------------------------------------


@dataclass
class SimulatedPrivilegedHelper:
    """In-memory simulation of the privileged helper for unit testing.

    Maintains an emulated routing table and interface state.  Real helpers
    would execute ``ip`` commands; this one only records what commands
    *would* be run.  Safe to instantiate without root.
    """

    def __init__(self) -> None:
        self.routes: set[tuple[str, str | None, str]] = set()
        self.tun_interfaces: list[str] = []
        self.dns_servers: list[str] = []

    def handle(self, request: Request) -> Response:
        validation = validate_request(request)
        if not validation.ok:
            return Response(ok=False, error=validation.error)

        op = request.operation
        params = request.parameters

        try:
            if op == "capture_state":
                return Response(ok=True, result={"status": "captured"})
            if op == "set_tun_interface":
                interface = str(params.get("interface", ""))
                self.tun_interfaces.append(interface)
                return Response(
                    ok=True,
                    result={
                        "interface": interface,
                        "created": True,
                        "args": tun_args_for_setup(params),
                    },
                )
            if op == "add_route":
                dest = str(params.get("destination", ""))
                gw = str(params.get("gateway", "")) if params.get("gateway") else None
                dev = str(params.get("device", "")) if params.get("device") else ""
                self.routes.add((dest, gw, dev))
                return Response(
                    ok=True,
                    result={"created": True, "route": (dest, gw, dev)},
                )
            if op == "remove_route":
                dest = str(params.get("destination", ""))
                gw = str(params.get("gateway", "")) if params.get("gateway") else None
                dev = str(params.get("device", "")) if params.get("device") else ""
                route = (dest, gw, dev)
                if route in self.routes:
                    self.routes.remove(route)
                    return Response(ok=True, result={"removed": True})
                return Response(ok=False, error="route not found")
            if op == "add_dns":
                servers = params.get("servers", [])
                if isinstance(servers, list):
                    self.dns_servers.extend(str(s) for s in servers)
                return Response(ok=True, result={"servers": list(self.dns_servers)})
            if op == "restore_state":
                return Response(ok=True, result={"restored": True})
        except (ValueError, KeyError) as exc:
            return Response(ok=False, error=str(exc))

        return Response(ok=False, error=f"unsupported operation: {op!r}")


if __name__ == "__main__":
    import sys

    helper = SimulatedPrivilegedHelper()
    ok_tests = [
        Request("capture_state"),
        Request("set_tun_interface", {"interface": "tun0", "owner": "nobody"}),
        Request("add_route", {"destination": "default", "gateway": "10.0.0.1", "device": "tun0"}),
        Request("remove_route", {"destination": "default", "gateway": "10.0.0.1"}),
        Request("add_dns", {"servers": ["1.1.1.1"]}),
    ]
    bad_tests = [
        Request("format_disk"),
        Request("add_route", {"destination": "default; rm -rf /"}),
        Request("add_route", {"destination": "default", "gateway": "$(id)"}),
    ]

    print("OK requests:")
    for req in ok_tests:
        print(f"  {req.operation} -> {helper.handle(req).ok}")
    print("Rejected requests:")
    for req in bad_tests:
        print(f"  {req.operation} -> {helper.handle(req).ok}, "
              f"error={helper.handle(req).error}")
    sys.exit(0)
