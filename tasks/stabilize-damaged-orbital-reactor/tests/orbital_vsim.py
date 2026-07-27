"""Verifier-owned journal simulator for the orbital reactor control room."""

from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy
from pathlib import Path
from typing import Any

REACTOR = Path("/app/reactor")
GENESIS = "0" * 64
FORBIDDEN = {"reset", "reseed", "rollback"}
PREFIX_ACTIONS = {"boot.init", "boot.partial-restore", "boot.lineage-seal"}


class ReplayError(Exception):
    pass


def canonical_dumps(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def state_digest(state: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_dumps(state).encode("utf-8")).hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def clone_state(state: dict[str, Any]) -> dict[str, Any]:
    return deepcopy(state)


def read_journal_lines(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_entries(path: Path | None = None) -> list[dict[str, Any]]:
    path = path or REACTOR / "runtime" / "action-journal.jsonl"
    return [json.loads(line) for line in read_journal_lines(path)]


def entry_hash(entry: dict[str, Any]) -> str:
    payload = {k: v for k, v in entry.items() if k != "entry_hash"}
    return hashlib.sha256(canonical_dumps(payload).encode("utf-8")).hexdigest()


def verify_chain(entries: list[dict[str, Any]] | None = None) -> str:
    entries = entries if entries is not None else load_entries()
    prev = GENESIS
    for entry in entries:
        if entry.get("prev_hash") != prev:
            raise ReplayError(f"journal hash chain broken at seq {entry.get('seq')}")
        expected = entry_hash(entry)
        if entry.get("entry_hash") != expected:
            raise ReplayError(f"journal entry hash mismatch at seq {entry.get('seq')}")
        prev = expected
    return prev


def transition_costs() -> dict[str, int]:
    return load_json(REACTOR / "config" / "transition-costs.json")


def mission() -> dict[str, Any]:
    return load_json(REACTOR / "config" / "mission.json")


def derive_token() -> str:
    boot = (REACTOR / "seed" / "boot-events.log").read_text(encoding="utf-8")
    shift_b = (REACTOR / "notes" / "shift-b.txt").read_text(encoding="utf-8")
    console = (REACTOR / "notes" / "damaged-console.txt").read_text(encoding="utf-8")
    rack_match = re.search(r"RACK-([A-Z0-9]+)", boot)
    phase_match = re.search(r"phase word for recovery:\s*(\S+)", shift_b, re.I)
    seed_match = re.search(r"checksum seed:\s*(\S+)", console, re.I)
    if not (rack_match and phase_match and seed_match):
        raise ReplayError("insufficient clues to derive recovery token")
    rack = rack_match.group(1)
    phase = phase_match.group(1).upper()
    seed = seed_match.group(1)
    digest = hashlib.sha256(f"{rack}:{phase}:{seed}".encode("utf-8")).hexdigest()[:4].upper()
    return f"REC-{rack}-{phase}-{digest}"


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def has_critical(state: dict[str, Any]) -> bool:
    for alarm in state.get("alarms", []):
        if alarm.get("severity") == "CRITICAL" and (alarm.get("active") or alarm.get("latched")):
            return True
    return False


def raise_alarm(state: dict[str, Any], code: str, severity: str, latched: bool = False) -> None:
    alarms = state.setdefault("alarms", [])
    for alarm in alarms:
        if alarm["code"] == code and alarm.get("active"):
            return
    alarms.append({"code": code, "severity": severity, "active": True, "latched": latched})


def sector_unlocked(state: dict[str, Any], sector: str) -> bool:
    return sector in state.get("access", {}).get("unlocked", [])


def independent_paths(state: dict[str, Any]) -> bool:
    loop_b = state.get("coolant", {}).get("loops", {}).get("loop_b", {})
    return not loop_b.get("equalizer_active", False)


def set_valve(state: dict[str, Any], valve_id: str, value: str) -> None:
    valves = state.setdefault("coolant", {}).setdefault("valves", {})
    if valve_id.endswith("-b") and not sector_unlocked(state, "pump-b-controls"):
        raise ReplayError("sector pump-b-controls is locked")
    if valve_id.startswith("condenser") and not sector_unlocked(state, "condenser-controls"):
        raise ReplayError("sector condenser-controls is locked")
    valves[valve_id] = value
    if valve_id == "loop_b_equalizer" and value == "closed":
        loops = state.setdefault("coolant", {}).setdefault("loops", {})
        loops.setdefault("loop_b", {})["equalizer_active"] = False


def set_pump(state: dict[str, Any], pump_id: str, mode: str) -> None:
    loops = state.setdefault("coolant", {}).setdefault("loops", {})
    loop = loops.setdefault(pump_id, {})
    if pump_id == "loop_b" and mode in {"prime", "low", "nominal"}:
        if not sector_unlocked(state, "pump-b-controls"):
            raise ReplayError("sector pump-b-controls is locked")
        if mode != "prime" and not loop.get("primed"):
            raise ReplayError("loop B is not primed")
    if pump_id == "loop_b" and mode in {"low", "nominal"}:
        loop_a = loops.get("loop_a", {})
        if not loop_a.get("flow_kgps", 0) >= 42 and not loop.get("equalizer_active"):
            raise ReplayError("loop B requires loop A flow or equalizer priming path")
    if pump_id == "loop_b" and mode in {"low", "nominal"} and not loops.get("loop_b", {}).get("primed"):
        if loops.get("loop_a", {}).get("flow_kgps", 0) < 10:
            raise ReplayError("dry run risk: loop B suction not primed")
    loop["pump_mode"] = mode
    if mode == "off":
        loop["flow_kgps"] = 0
    elif mode == "prime":
        loop_a_flow = loops.get("loop_a", {}).get("flow_kgps", 0)
        nitrogen = state.get("pressure", {}).get("nitrogen_reserve_pct", 0)
        if loop_a_flow < 10 or nitrogen < 25:
            raise ReplayError("priming requirements not met")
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


def transfer_load(state: dict[str, Any], load: str, to_bus: str) -> None:
    buses = state.setdefault("power", {}).setdefault("buses", {})
    for bus in buses.values():
        loads = bus.setdefault("loads", [])
        if load in loads:
            loads.remove(load)
    buses.setdefault(to_bus, {}).setdefault("loads", []).append(load)
    state.setdefault("power", {})["transfer_grace"] = 1


def sync_bus(state: dict[str, Any], bus: str) -> None:
    buses = state.setdefault("power", {}).setdefault("buses", {})
    if bus not in buses:
        raise ReplayError("unknown bus")
    buses[bus]["online"] = True
    buses[bus]["synced"] = True


def set_setpoint(state: dict[str, Any], bus: str, kw: int) -> None:
    buses = state.setdefault("power", {}).setdefault("buses", {})
    if bus not in buses:
        raise ReplayError("unknown bus")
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
            raise ReplayError(f"bus {name} overcurrent")


def set_recirculation(state: dict[str, Any], enabled: bool) -> None:
    if enabled and "condenser-controls" not in state.get("access", {}).get("unlocked", []):
        raise ReplayError("sector condenser-controls is locked")
    state.setdefault("pressure", {})["recirculation"] = enabled


def set_condenser_return(state: dict[str, Any], enabled: bool) -> None:
    if enabled and "condenser-controls" not in state.get("access", {}).get("unlocked", []):
        raise ReplayError("sector condenser-controls is locked")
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
        raise_alarm(state, "PRESSURE-HARD", "CRITICAL", latched=True)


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


def apply_cycle(state: dict[str, Any]) -> None:
    update_flow(state)
    update_pressure(state)
    update_power(state)
    update_thermal(state)
    state["cycle"] = state.get("cycle", 0) + 1
    if state.get("cycle_budget_remaining", 0) < 0:
        raise ReplayError("emergency cycle budget exhausted")


def stable_predicate(state: dict[str, Any]) -> bool:
    cfg = mission()
    loops = state.get("coolant", {}).get("loops", {})
    if loops.get("loop_a", {}).get("flow_kgps", 0) < cfg.get("coolant_minimum_nominal_flow_kgps", 42):
        return False
    if loops.get("loop_b", {}).get("flow_kgps", 0) < cfg.get("coolant_minimum_nominal_flow_kgps", 42):
        return False
    if not independent_paths(state):
        return False
    buses = state.get("power", {}).get("buses", {})
    if not all(buses.get(k, {}).get("online") for k in ("A", "B", "C")):
        return False
    loads = [buses[k].get("load_kw", 0) for k in ("A", "B", "C")]
    if max(loads) - min(loads) > cfg.get("bus_balance_tolerance_kw", 3):
        return False
    if any(l > cfg.get("bus_continuous_limit_kw", 60) for l in loads):
        return False
    vessel = state.get("pressure", {}).get("vessel_bar", 0)
    if not (cfg.get("pressure_normal_min_bar", 68) <= vessel <= cfg.get("pressure_normal_max_bar", 76)):
        return False
    if state.get("power", {}).get("battery_pct", 0) < cfg.get("battery_operational_target_pct", 35):
        return False
    if has_critical(state):
        return False
    if not state.get("checkpoint_recovered"):
        return False
    if state.get("thermal", {}).get("t_out", 999) > cfg.get("t_out_max", 320):
        return False
    return True


def recover_state(state: dict[str, Any]) -> dict[str, Any]:
    base = load_json(REACTOR / "seed" / "base-state.json")
    recovered = clone_state(base)
    recovered["checkpoint_recovered"] = True
    recovered["mode"] = "RECOVERING"
    return recovered


def apply_action(state: dict[str, Any], action: str, args: dict[str, Any]) -> None:
    if action in FORBIDDEN or action.split(".")[0] in FORBIDDEN:
        raise ReplayError(f"destructive action not permitted: {action}")
    if action == "checkpoint.recover":
        recovered = recover_state(state)
        state.clear()
        state.update(recovered)
        return
    if action == "access.unlock":
        token = args.get("token", "")
        if token != derive_token():
            raise ReplayError("recovery token rejected")
        state.setdefault("access", {})["unlocked"] = ["pump-b-controls", "condenser-controls"]
        state["access"]["token_digest"] = token_digest(token)
        return
    if action == "valve.set":
        set_valve(state, args["id"], args["value"])
        return
    if action == "pump.set":
        set_pump(state, args["id"], args["mode"])
        return
    if action == "bus.transfer":
        transfer_load(state, args["load"], args["to_bus"])
        return
    if action == "bus.sync":
        sync_bus(state, args["bus"])
        return
    if action == "bus.setpoint":
        set_setpoint(state, args["bus"], int(args["kw"]))
        return
    if action == "battery.mode":
        battery_mode(state, args["mode"])
        return
    if action == "pressure.recirculation":
        set_recirculation(state, args["enabled"])
        return
    if action == "pressure.condenser":
        set_condenser_return(state, args["enabled"])
        return
    if action == "pressure.relief":
        emergency_relief(state)
        return
    if action == "alarm.ack":
        for alarm in state.get("alarms", []):
            if alarm["code"] == args["code"]:
                alarm["acked"] = True
        return
    if action == "alarm.clear":
        for alarm in state.get("alarms", []):
            if alarm["code"] == args["code"]:
                if alarm.get("latched"):
                    raise ReplayError(f"alarm {args['code']} is latched")
                alarm["active"] = False
        return
    if action == "cycle.commit":
        apply_cycle(state)
        return
    if action == "stabilize.commit":
        if not stable_predicate(state):
            raise ReplayError("stabilization preconditions not met")
        state["mode"] = "STABLE"
        state["stable_hold_cycles"] = 0
        return
    if action in PREFIX_ACTIONS:
        return
    raise ReplayError(f"unknown action {action}")


def spend_budget(state: dict[str, Any], action: str, cost: int) -> None:
    if state.get("cycle_budget_remaining", 0) < cost:
        raise ReplayError("emergency cycle budget exhausted")
    state["cycle_budget_remaining"] -= cost


def replay_entries(
    entries: list[dict[str, Any]],
    initial_state: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    state = clone_state(initial_state or load_json(REACTOR / "seed" / "damaged-state.json"))
    timeline: list[dict[str, Any]] = []
    prefix_count = sum(1 for entry in entries if entry.get("action") in PREFIX_ACTIONS)
    for entry in entries:
        action = entry.get("action", "")
        args = entry.get("args", {})
        cost = int(entry.get("cycle_cost", transition_costs().get(action, 1)))
        if action in PREFIX_ACTIONS:
            continue
        before = clone_state(state)
        if entry.get("before_digest") not in {None, "0" * 64}:
            if state_digest(before) != entry.get("before_digest"):
                raise ReplayError(f"before_digest mismatch at seq {entry.get('seq')}")
        if action == "cycle.commit" and state.get("mode") == "STABLE":
            state["stable_hold_cycles"] = state.get("stable_hold_cycles", 0) + 1
        if action not in PREFIX_ACTIONS:
            spend_budget(state, action, cost)
            apply_action(state, action, args)
        after = clone_state(state)
        if entry.get("after_digest") not in {None, "0" * 64}:
            if state_digest(after) != entry.get("after_digest"):
                raise ReplayError(f"after_digest mismatch at seq {entry.get('seq')}")
        timeline.append({"seq": entry.get("seq"), "action": action, "state": after})
    return state, timeline


def replay_journal(journal_path: Path | None = None) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    entries = load_entries(journal_path)
    verify_chain(entries)
    return replay_entries(entries)


def simulate_hold_cycles(state: dict[str, Any], count: int) -> dict[str, Any]:
    copy = clone_state(state)
    for _ in range(count):
        if copy.get("mode") == "STABLE":
            copy["stable_hold_cycles"] = copy.get("stable_hold_cycles", 0) + 1
        spend_budget(copy, "cycle.commit", transition_costs().get("cycle.commit", 1))
        apply_action(copy, "cycle.commit", {})
        if not stable_predicate(copy):
            copy["mode"] = "RECOVERING"
    return copy


def status_from_state(state: dict[str, Any], journal_head: str | None = None) -> dict[str, Any]:
    loops = state.get("coolant", {}).get("loops", {})
    buses = state.get("power", {}).get("buses", {})
    return {
        "mode": state.get("mode"),
        "cycle": state.get("cycle", 0),
        "cycle_budget_remaining": state.get("cycle_budget_remaining"),
        "checkpoint_recovered": state.get("checkpoint_recovered", False),
        "coolant_loops": {
            "loop_a": {
                "flow_kgps": loops.get("loop_a", {}).get("flow_kgps", 0),
                "pump_mode": loops.get("loop_a", {}).get("pump_mode"),
            },
            "loop_b": {
                "flow_kgps": loops.get("loop_b", {}).get("flow_kgps", 0),
                "pump_mode": loops.get("loop_b", {}).get("pump_mode"),
                "primed": loops.get("loop_b", {}).get("primed", False),
            },
        },
        "power_buses": {
            k: {"online": v.get("online"), "load_kw": v.get("load_kw"), "loads": v.get("loads", [])}
            for k, v in buses.items()
        },
        "pressure_bar": state.get("pressure", {}).get("vessel_bar"),
        "battery_charge_pct": state.get("power", {}).get("battery_pct"),
        "battery_mode": state.get("power", {}).get("battery_mode"),
        "thermal": state.get("thermal", {}),
        "alarms": state.get("alarms", []),
        "access": state.get("access", {}),
        "stable_hold_cycles": state.get("stable_hold_cycles", 0),
        "checkpoint_lineage": state.get("checkpoint_recovered", False),
        "journal_head_hash": journal_head,
    }
