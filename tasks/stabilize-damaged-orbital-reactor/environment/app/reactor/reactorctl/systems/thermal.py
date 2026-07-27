from __future__ import annotations

from typing import Any


def update_thermal(state: dict[str, Any]) -> None:
    thermal = state.setdefault("thermal", {})
    loops = state.get("coolant", {}).get("loops", {})
    flow = loops.get("loop_a", {}).get("flow_kgps", 0) + loops.get("loop_b", {}).get("flow_kgps", 0)
    t_out = max(280, 520 - flow * 3)
    lag = thermal.setdefault("t_shield_history", [])
    lag.append(t_out)
    if len(lag) > 2:
        lag.pop(0)
    thermal["t_out"] = t_out
    thermal["t_shield"] = lag[0] if lag else t_out
