from __future__ import annotations

from copy import deepcopy
from typing import Any

from reactorctl.alarms import has_critical
from reactorctl.state import clone_state, load_mission
from reactorctl.systems import coolant, power, pressure, thermal


def apply_cycle(state: dict[str, Any]) -> None:
    coolant.update_flow(state)
    pressure.update_pressure(state)
    power.update_power(state)
    thermal.update_thermal(state)
    state["cycle"] = state.get("cycle", 0) + 1
    if state.get("cycle_budget_remaining", 0) < 0:
        from reactorctl.errors import InterlockError

        raise InterlockError("emergency cycle budget exhausted")


def stable_predicate(state: dict[str, Any]) -> bool:
    mission = load_mission()
    loops = state.get("coolant", {}).get("loops", {})
    if loops.get("loop_a", {}).get("flow_kgps", 0) < 42:
        return False
    if loops.get("loop_b", {}).get("flow_kgps", 0) < 42:
        return False
    if not coolant.independent_paths(state):
        return False
    buses = state.get("power", {}).get("buses", {})
    if not all(buses.get(k, {}).get("online") for k in ("A", "B", "C")):
        return False
    loads = [buses[k].get("load_kw", 0) for k in ("A", "B", "C")]
    if max(loads) - min(loads) > 3:
        return False
    if any(l > 60 for l in loads):
        return False
    vessel = state.get("pressure", {}).get("vessel_bar", 0)
    if not (68 <= vessel <= 76):
        return False
    if state.get("power", {}).get("battery_pct", 0) < 35:
        return False
    if has_critical(state):
        return False
    if not state.get("checkpoint_recovered"):
        return False
    if state.get("thermal", {}).get("t_out", 999) > mission.get("t_out_max", 320):
        return False
    return True


def simulate_cycles(state: dict[str, Any], count: int) -> dict[str, Any]:
    copy = clone_state(state)
    for _ in range(count):
        apply_cycle(copy)
        if copy.get("mode") != "STABLE" and stable_predicate(copy):
            copy["mode"] = "STABLE"
        if not stable_predicate(copy) and copy.get("mode") == "STABLE":
            copy["mode"] = "RECOVERING"
    return copy
