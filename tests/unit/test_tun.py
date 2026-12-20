"""TUN networking unit tests."""

from __future__ import annotations

from nettunnel.infrastructure.networking.privileged import (
    ALLOWED_OPERATIONS,
    Request,
    SimulatedPrivilegedHelper,
    validate_request,
)
from nettunnel.infrastructure.networking.route_state import (
    CapturedState,
    InterfaceState,
    RouteState,
)
from nettunnel.infrastructure.networking.tun_manager import TUNManager


def test_allowed_operations_set():
    assert "add_route" in ALLOWED_OPERATIONS
    assert "set_tun_interface" in ALLOWED_OPERATIONS
    assert "remove_route" in ALLOWED_OPERATIONS


def test_reject_unknown_operation():
    req = Request(operation="rm -rf /", parameters={})
    result = validate_request(req)
    assert not result.ok
    assert "not permitted" in result.error


def test_reject_malicious_parameters():
    req = Request(operation="add_route", parameters={"destination": "default; rm -rf /"})
    result = validate_request(req)
    assert not result.ok


def test_accept_valid_request():
    req = Request(operation="add_route", parameters={"destination": "default", "gateway": "", "device": "tun0", "metric": 100})
    result = validate_request(req)
    assert result.ok


def test_simulated_helper_set_tun_interface():
    helper = SimulatedPrivilegedHelper()
    req = Request(operation="set_tun_interface", parameters={"interface": "tun0", "owner": "nobody", "persist": True})
    resp = helper.handle(req)
    assert resp.ok is True
    assert "tun0" in helper.tun_interfaces


def test_simulated_helper_rejects_malicious():
    helper = SimulatedPrivilegedHelper()
    req = Request(operation="add_route", parameters={"destination": "default; rm -rf /"})
    resp = helper.handle(req)
    assert resp.ok is False


def test_captured_state_serialization_roundtrip():
    state = CapturedState(
        interfaces=[InterfaceState(name="eth0", address="192.168.1.1")],
        routes=[RouteState(destination="default", gateway="192.168.1.1", device="eth0")],
    )
    from nettunnel.infrastructure.networking.route_state import dict_to_state, state_to_dict
    d = state_to_dict(state)
    restored = dict_to_state(d)
    assert len(restored.interfaces) == 1
    assert len(restored.routes) == 1


def test_tun_manager_start_and_stop():
    manager = TUNManager(helper=SimulatedPrivilegedHelper())
    txn = manager.start("tun0")
    assert txn is not None
    assert manager.status()["mode"] == "active"
    assert manager.stop() is True
    assert manager.status()["mode"] == "idle"
