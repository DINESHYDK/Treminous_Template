from __future__ import annotations

from collections.abc import Callable
from typing import Any

from reactorctl import access, alarms, checkpoints
from reactorctl.errors import InterlockError, ReactorError
from reactorctl.journal import append_entry
from reactorctl.paths import config_dir
from reactorctl.simulator import apply_cycle, stable_predicate
from reactorctl.state import clone_state, load_json, save_state
from reactorctl.systems import coolant, power, pressure


def costs() -> dict[str, int]:
    return load_json(config_dir() / "transition-costs.json")


def spend(state: dict[str, Any], action: str) -> int:
    return int(costs().get(action, 1))


def mutate(state: dict[str, Any], action: str, args: dict[str, Any], fn: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    before = clone_state(state)
    cost = spend(state, action)
    if state.get("cycle_budget_remaining", 0) < cost:
        raise InterlockError("emergency cycle budget exhausted")
    fn(state)
    state["cycle_budget_remaining"] -= cost
    after = clone_state(state)
    entry = append_entry(action, args, cost, before, after)
    checkpoints.refresh(after, entry["entry_hash"])
    save_state(after)
    return after


def dispatch(state: dict[str, Any], action: str, args: dict[str, Any]) -> dict[str, Any]:
    if action in {"reset", "reseed", "rollback"}:
        raise InterlockError("destructive action not permitted")

    def do_checkpoint_recover(s: dict[str, Any]) -> None:
        recovered = checkpoints.recover(s)
        s.clear()
        s.update(recovered)

    handlers: dict[str, Callable[[dict[str, Any]], None]] = {
        "checkpoint.recover": do_checkpoint_recover,
        "access.unlock": lambda s: access.unlock(s, args["token"]),
        "valve.set": lambda s: coolant.set_valve(s, args["id"], args["value"]),
        "pump.set": lambda s: coolant.set_pump(s, args["id"], args["mode"]),
        "bus.transfer": lambda s: power.transfer_load(s, args["load"], args["to_bus"]),
        "bus.sync": lambda s: power.sync_bus(s, args["bus"]),
        "bus.setpoint": lambda s: power.set_setpoint(s, args["bus"], int(args["kw"])),
        "battery.mode": lambda s: power.battery_mode(s, args["mode"]),
        "pressure.recirculation": lambda s: pressure.set_recirculation(s, args["enabled"]),
        "pressure.condenser": lambda s: pressure.set_condenser_return(s, args["enabled"]),
        "pressure.relief": lambda s: pressure.emergency_relief(s),
        "alarm.ack": lambda s: alarms.ack_alarm(s, args["code"]),
        "alarm.clear": lambda s: alarms.clear_alarm(s, args["code"]),
        "cycle.commit": lambda s: _cycle_commit(s),
        "stabilize.commit": lambda s: _stabilize(s),
    }
    if action not in handlers:
        raise ReactorError(f"unknown action {action}")
    return mutate(state, action, args, handlers[action])


def _cycle_commit(state: dict[str, Any]) -> None:
    if state.get("mode") == "STABLE":
        state["stable_hold_cycles"] = state.get("stable_hold_cycles", 0) + 1
    apply_cycle(state)


def _stabilize(state: dict[str, Any]) -> None:
    if not stable_predicate(state):
        raise InterlockError("stabilization preconditions not met")
    state["mode"] = "STABLE"
    state["stable_hold_cycles"] = 0
