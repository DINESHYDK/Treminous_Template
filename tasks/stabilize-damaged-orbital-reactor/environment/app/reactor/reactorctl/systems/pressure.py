from __future__ import annotations

from typing import Any

from reactorctl.errors import InterlockError


def set_recirculation(state: dict[str, Any], enabled: bool) -> None:
    if enabled and "condenser-controls" not in state.get("access", {}).get("unlocked", []):
        raise InterlockError("sector condenser-controls is locked")
    state.setdefault("pressure", {})["recirculation"] = enabled


def set_condenser_return(state: dict[str, Any], enabled: bool) -> None:
    if enabled and "condenser-controls" not in state.get("access", {}).get("unlocked", []):
        raise InterlockError("sector condenser-controls is locked")
    state.setdefault("pressure", {})["condenser_return"] = enabled


def emergency_relief(state: dict[str, Any]) -> None:
    pressure = state.setdefault("pressure", {})
    pressure["vessel_bar"] = max(68, pressure.get("vessel_bar", 80) - 8)
    reserve = max(0, pressure.get("nitrogen_reserve_pct", 100) - 35)
    pressure["nitrogen_reserve_pct"] = reserve
    pressure["relief_used"] = True


def update_pressure(state: dict[str, Any]) -> None:
    pressure = state.setdefault("pressure", {})
    vessel = pressure.get("vessel_bar", 80)
    if pressure.get("recirculation") and pressure.get("condenser_return"):
        vessel = max(68, vessel - 3)
    else:
        vessel += 2
    pressure["vessel_bar"] = vessel
    if vessel > 92:
        from reactorctl.alarms import raise_alarm

        raise_alarm(state, "PRESSURE-HARD", "CRITICAL", latched=True)
