from __future__ import annotations

from typing import Any

from reactorctl.errors import InterlockError


def transfer_load(state: dict[str, Any], load: str, to_bus: str) -> None:
    buses = state.setdefault("power", {}).setdefault("buses", {})
    for name, bus in buses.items():
        loads = bus.setdefault("loads", [])
        if load in loads:
            loads.remove(load)
    buses.setdefault(to_bus, {}).setdefault("loads", []).append(load)
    state.setdefault("power", {})["transfer_grace"] = 1


def sync_bus(state: dict[str, Any], bus: str) -> None:
    buses = state.setdefault("power", {}).setdefault("buses", {})
    if bus not in buses:
        raise InterlockError("unknown bus")
    buses[bus]["online"] = True
    buses[bus]["synced"] = True


def set_setpoint(state: dict[str, Any], bus: str, kw: int) -> None:
    buses = state.setdefault("power", {}).setdefault("buses", {})
    if bus not in buses:
        raise InterlockError("unknown bus")
    buses[bus]["load_kw"] = kw


def battery_mode(state: dict[str, Any], mode: str) -> None:
    state.setdefault("power", {})["battery_mode"] = mode


def update_power(state: dict[str, Any]) -> None:
    power = state.setdefault("power", {})
    buses = power.setdefault("buses", {})
    if "access-rack" in buses.get("C", {}).get("loads", []):
        power["battery_pct"] = max(0, power.get("battery_pct", 0) - 2)
    elif power.get("battery_mode") == "charge-support":
        power["battery_pct"] = min(100, power.get("battery_pct", 0) + 3)
    grace = power.get("transfer_grace", 0)
    if grace > 0:
        power["transfer_grace"] = grace - 1
    for name, bus in buses.items():
        if bus.get("load_kw", 0) > 60 and power.get("transfer_grace", 0) == 0:
            raise InterlockError(f"bus {name} overcurrent")


def balanced(state: dict[str, Any]) -> bool:
    loads = [b.get("load_kw", 0) for b in state.get("power", {}).get("buses", {}).values() if b.get("online")]
    if len(loads) < 3:
        return False
    return max(loads) - min(loads) <= 3
