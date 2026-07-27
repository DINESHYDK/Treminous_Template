from __future__ import annotations

import json
from typing import Any

from reactorctl.simulator import simulate_cycles, stable_predicate
from reactorctl.state import clone_state


def forecast(state: dict[str, Any], cycles: int) -> dict[str, Any]:
    copy = clone_state(state)
    projected = simulate_cycles(copy, cycles)
    return {
        "cycles": cycles,
        "projected_pressure_bar": projected.get("pressure", {}).get("vessel_bar"),
        "projected_battery_pct": projected.get("power", {}).get("battery_pct"),
        "would_be_stable": stable_predicate(projected),
    }


def status_json(state: dict[str, Any]) -> dict[str, Any]:
    loops = state.get("coolant", {}).get("loops", {})
    buses = state.get("power", {}).get("buses", {})
    return {
        "mode": state.get("mode"),
        "cycle": state.get("cycle", 0),
        "cycle_budget_remaining": state.get("cycle_budget_remaining"),
        "checkpoint_recovered": state.get("checkpoint_recovered", False),
        "coolant_loops": {
            "loop_a": {"flow_kgps": loops.get("loop_a", {}).get("flow_kgps", 0), "pump_mode": loops.get("loop_a", {}).get("pump_mode")},
            "loop_b": {"flow_kgps": loops.get("loop_b", {}).get("flow_kgps", 0), "pump_mode": loops.get("loop_b", {}).get("pump_mode"), "primed": loops.get("loop_b", {}).get("primed", False)},
        },
        "power_buses": {k: {"online": v.get("online"), "load_kw": v.get("load_kw"), "loads": v.get("loads", [])} for k, v in buses.items()},
        "pressure_bar": state.get("pressure", {}).get("vessel_bar"),
        "battery_charge_pct": state.get("power", {}).get("battery_pct"),
        "battery_mode": state.get("power", {}).get("battery_mode"),
        "thermal": state.get("thermal", {}),
        "alarms": state.get("alarms", []),
        "access": state.get("access", {}),
        "stable_hold_cycles": state.get("stable_hold_cycles", 0),
        "checkpoint_lineage": state.get("checkpoint_recovered", False),
        "journal_head_hash": None,
    }
