from __future__ import annotations

from typing import Any

from reactorctl.errors import InterlockError


def sector_unlocked(state: dict[str, Any], sector: str) -> bool:
    return sector in state.get("access", {}).get("unlocked", [])


def set_valve(state: dict[str, Any], valve_id: str, value: str) -> None:
    valves = state.setdefault("coolant", {}).setdefault("valves", {})
    if valve_id.endswith("-b") and not sector_unlocked(state, "pump-b-controls"):
        raise InterlockError("sector pump-b-controls is locked")
    if valve_id.startswith("condenser") and not sector_unlocked(state, "condenser-controls"):
        raise InterlockError("sector condenser-controls is locked")
    valves[valve_id] = value
    if valve_id == "loop_b_equalizer" and value == "closed":
        loops = state.setdefault("coolant", {}).setdefault("loops", {})
        loops.setdefault("loop_b", {})["equalizer_active"] = False


def set_pump(state: dict[str, Any], pump_id: str, mode: str) -> None:
    loops = state.setdefault("coolant", {}).setdefault("loops", {})
    loop = loops.setdefault(pump_id, {})
    if pump_id == "loop_b" and mode in {"prime", "low", "nominal"}:
        if not sector_unlocked(state, "pump-b-controls"):
            raise InterlockError("sector pump-b-controls is locked")
        if mode != "prime" and not loop.get("primed"):
            raise InterlockError("loop B is not primed")
        if mode in {"low", "nominal"} and not loop.get("primed"):
            raise InterlockError("cannot start loop B pump without priming")
    if pump_id == "loop_b" and mode in {"low", "nominal"}:
        loop_a = loops.get("loop_a", {})
        if not loop_a.get("flow_kgps", 0) >= 42 and not loop.get("equalizer_active"):
            raise InterlockError("loop B requires loop A flow or equalizer priming path")
    if (
        pump_id == "loop_b"
        and mode in {"low", "nominal"}
        and not loops.get("loop_b", {}).get("primed")
        and loops.get("loop_a", {}).get("flow_kgps", 0) < 10
    ):
        raise InterlockError("dry run risk: loop B suction not primed")
    loop["pump_mode"] = mode
    if mode == "off":
        loop["flow_kgps"] = 0
    elif mode == "prime":
        loop_a_flow = loops.get("loop_a", {}).get("flow_kgps", 0)
        nitrogen = state.get("pressure", {}).get("nitrogen_reserve_pct", 0)
        if loop_a_flow < 10 or nitrogen < 25:
            raise InterlockError("priming requirements not met")
        loop["primed"] = True
        loop["equalizer_active"] = True
    elif mode == "low":
        loop["flow_kgps"] = 30
    elif mode == "nominal":
        loop["flow_kgps"] = 45


def update_flow(state: dict[str, Any]) -> None:
    loops = state.setdefault("coolant", {}).setdefault("loops", {})
    valves = state.setdefault("coolant", {}).setdefault("valves", {})
    loop_a = loops.setdefault("loop_a", {})
    if loop_a.get("pump_mode") == "nominal" and valves.get("loop_a_discharge") == "open":
        loop_a["flow_kgps"] = 45
    elif loop_a.get("pump_mode") == "low":
        loop_a["flow_kgps"] = 30
    elif loop_a.get("pump_mode") == "off":
        loop_a["flow_kgps"] = 0
    loop_b = loops.setdefault("loop_b", {})
    if loop_b.get("pump_mode") == "nominal" and loop_b.get("primed"):
        loop_b["flow_kgps"] = 45
    elif loop_b.get("pump_mode") == "low" and loop_b.get("primed"):
        loop_b["flow_kgps"] = 30


def independent_paths(state: dict[str, Any]) -> bool:
    loops = state.get("coolant", {}).get("loops", {})
    loop_b = loops.get("loop_b", {})
    return not loop_b.get("equalizer_active", False)
