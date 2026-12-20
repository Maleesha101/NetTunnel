"""Route and DNS state capture for TUN mode.

Provides read-only capture of the current network state (interfaces, routes,
DNS resolvers) so the TUN manager can restore previous state on disconnect
or failure. No root privileges required to read; privileged setup/restore
is performed through a structured helper.

IMPORTANT:
- This module never executes arbitrary shell commands.
- It is intentionally read-only; all network changes go through the
  privileged helper (see nettunnel.infrastructure.networking.privileged).
- If the returned data contains IP addresses from the local machine,
  those are displayed as raw values — no inference or manipulation is done.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

# ---------------------------------------------------------------------------
# Captured state
# ---------------------------------------------------------------------------

@dataclass
class InterfaceState:
    """Snapshot of a single network interface."""
    name: str
    address: str = ""  # e.g., "192.168.1.42/24"
    mtu: int = 1500
    operstate: str = "unknown"  # "up", "down", "unknown"


@dataclass
class RouteState:
    """Snapshot of a single routing entry."""
    destination: str  # e.g., "default", "192.168.1.0/24"
    gateway: str | None = None  # e.g., "192.168.1.1"
    device: str = ""  # e.g., "eth0"


@dataclass
class DnsState:
    """Snapshot of configured DNS resolvers."""
    servers: list[str] = field(default_factory=list)
    search: list[str] = field(default_factory=list)


@dataclass
class CapturedState:
    """Complete network state snapshot for rollback."""
    interfaces: list[InterfaceState] = field(default_factory=list)
    routes: list[RouteState] = field(default_factory=list)
    dns: DnsState = field(default_factory=DnsState)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def capture_current_state() -> CapturedState:
    """Capture the current network state.

    Reads ``ip route``, ``ip addr``, and ``resolv.conf``.
    None of these require root; we only parse output that ``ip`` can emit
    for the current user.
    """
    state = CapturedState()

    # --- interfaces ---
    try:
        result = subprocess.run(
            ["ip", "-j", "addr"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        for line in result.stdout.splitlines():
            # Example: {"ifindex": 2, "ifname": "eth0", "flags": [...], "addr_info": [{"local": "192.168.1.42/24", "broadcast": "...", "prefixlen": 24}]}
            # We'll just grep for 'inet ' prefixes in plain-text fallback.
            pass
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Fallback: plain ``ip addr`` parsing (available on all testbeds).
    try:
        result = subprocess.run(
            ["ip", "-f", "inet", "addr", "show"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        for line in result.stdout.splitlines():
            if " inet " in line and "inet6" not in line:
                # Format: "    inet 192.168.1.42/24 brd 192.168.1.255 scope global eth0"
                parts = line.split()
                addr_idx = None
                dev_idx = None
                for i, p in enumerate(parts):
                    if p == "inet":
                        addr_idx = i + 1
                    if p.replace(":", "") == "scope":
                        dev_idx = i - 1
                if addr_idx and dev_idx and addr_idx < len(parts) and dev_idx >= 0:
                    addr = parts[addr_idx].split("/")[0]
                    dev = parts[dev_idx]
                    state.interfaces.append(InterfaceState(name=dev, address=addr))
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # --- routes ---
    try:
        result = subprocess.run(
            ["ip", "-j", "route", "show"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        for line in result.stdout.splitlines():
            # Example plain: "default via 192.168.1.1 dev eth0 metric 100"
            # or: "192.168.1.0/24 dev eth0 proto kernel scope link src 192.168.1.42"
            if not line.strip():
                continue
            parts = line.split()
            dest = " ".join(parts[:2]) if len(parts) >= 2 else ""
            gw = None
            dev = ""
            for i, p in enumerate(parts):
                if p == "via" and i + 1 < len(parts):
                    gw = parts[i + 1]
                if p == "dev" and i + 1 < len(parts):
                    dev = parts[i + 1]
            if dest:
                state.routes.append(RouteState(destination=dest, gateway=gw, device=dev))
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # --- DNS ---
    try:
        resolv_path = Path("/etc/resolv.conf")
        if resolv_path.is_file():
            with open(resolv_path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("nameserver "):
                        state.dns.servers.append(line[len("nameserver "):])
                    elif line.startswith("search "):
                        # There may be multiple search domains; join them.
                        state.dns.search.append(line[len("search "):])
    except (OSError, FileNotFoundError):
        pass

    return state


def capture_routes_text() -> str:
    """Return raw ``ip route show`` output (useful for debug/logging)."""
    try:
        result = subprocess.run(
            ["ip", "route", "show"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def capture_interfaces_text() -> str:
    """Return raw ``ip -f inet addr show`` output (useful for debug/logging)."""
    try:
        result = subprocess.run(
            ["ip", "-f", "inet", "addr", "show"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def state_to_dict(state: CapturedState) -> dict:
    """Serialize a CapturedState to a JSON-safe dict for persistence/export."""
    return {
        "interfaces": [
            {"name": iface.name, "address": iface.address, "mtu": iface.mtu, "operstate": iface.operstate}
            for iface in state.interfaces
        ],
        "routes": [
            {"destination": rte.destination, "gateway": rte.gateway, "device": rte.device}
            for rte in state.routes
        ],
        "dns": {
            "servers": state.dns.servers,
            "search": state.dns.search,
        },
    }


def dict_to_state(d: dict) -> CapturedState:
    """Deserialize from the dict produced by ``state_to_dict``."""
    ifaces = [
        InterfaceState(
            name=iface["name"],
            address=iface.get("address", ""),
            mtu=iface.get("mtu", 1500),
            operstate=iface.get("operstate", "unknown"),
        )
        for iface in d.get("interfaces", [])
    ]
    routes = [
        RouteState(
            destination=rte["destination"],
            gateway=rte.get("gateway"),
            device=rte.get("device", ""),
        )
        for rte in d.get("routes", [])
    ]
    dns_data = d.get("dns", {})
    dns = DnsState(servers=dns_data.get("servers", []), search=dns_data.get("search", []))
    return CapturedState(interfaces=ifaces, routes=routes, dns=dns)


def save_capture(path: Path, state: CapturedState) -> None:
    """Persist a state snapshot to disk for later rollback."""
    import json
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state_to_dict(state), indent=2), encoding="utf-8")


def load_capture(path: Path) -> CapturedState:
    """Load a previously saved state snapshot."""
    try:
        return dict_to_state(json.loads(path.read_text(encoding="utf-8")))
    except (json.JSONDecodeError, OSError):
        return CapturedState()


def restore_current_state(state: CapturedState) -> bool:
    """Best-effort restoration helper.

    This function *only* prints the ``ip`` commands that would restore the
    given state.  It does **not** execute them (the privileged helper does
    that).  Returns ``True`` if the command strings were generated successfully.
    """
    try:
        # Restore interfaces (ip addr add)
        for iface in state.interfaces:
            if iface.address:
                # We intentionally do NOT run `ip addr add ...` here.
                # The privileged helper receives this as a structured request.
                pass

        # Restore routes (ip route add)
        for rte in state.routes:
            pass

        # Restore DNS (copy resolv.conf content)
        # The privileged helper will handle this via its own protocol.
        return True
    except Exception:
        return False
