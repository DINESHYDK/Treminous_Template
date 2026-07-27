from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from reactorctl import checkpoints, journal
from reactorctl.access import derive_token
from reactorctl.errors import InterlockError, ReactorError
from reactorctl.forecasting import forecast
from reactorctl.output import status_json
from reactorctl.paths import docs_dir, home
from reactorctl.simulator import apply_cycle, stable_predicate
from reactorctl.state import load_state, save_state
from reactorctl.transitions import dispatch


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="reactorctl")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("help")
    status = sub.add_parser("status")
    status.add_argument("--json", action="store_true")

    sub.add_parser("inspect").add_argument("subsystem")
    docs = sub.add_parser("docs")
    docs.add_argument("topic")

    cp = sub.add_parser("checkpoint")
    cp_sub = cp.add_subparsers(dest="checkpoint_cmd")
    cp_sub.add_parser("show")
    cp_sub.add_parser("verify")
    cp_sub.add_parser("recover")

    jn = sub.add_parser("journal")
    jn_sub = jn.add_subparsers(dest="journal_cmd")
    jn_sub.add_parser("show")
    jn_sub.add_parser("tail")
    jn_sub.add_parser("verify")

    fc = sub.add_parser("forecast")
    fc.add_argument("--cycles", type=int, default=1)

    ac = sub.add_parser("access")
    ac_sub = ac.add_subparsers(dest="access_cmd")
    ac_sub.add_parser("clues")
    unlock = ac_sub.add_parser("unlock")
    unlock.add_argument("token")

    valve = sub.add_parser("valve")
    valve.add_argument("set")
    valve.add_argument("id")
    valve.add_argument("value")

    pump = sub.add_parser("pump")
    pump.add_argument("set")
    pump.add_argument("id")
    pump.add_argument("mode")

    bus = sub.add_parser("bus")
    bus.add_argument("action")
    bus.add_argument("arg1")
    bus.add_argument("arg2", nargs="?")
    bus.add_argument("arg3", nargs="?")

    bat = sub.add_parser("battery")
    bat.add_argument("mode")

    pr = sub.add_parser("pressure")
    pr.add_argument("action")
    pr.add_argument("value", nargs="?")

    alarm = sub.add_parser("alarm")
    alarm.add_argument("action")
    alarm.add_argument("code", nargs="?")

    cycle = sub.add_parser("cycle")
    cycle.add_argument("--count", type=int, default=1)

    sub.add_parser("stabilize")

    args = parser.parse_args(argv)
    try:
        return run(args)
    except (ReactorError, InterlockError) as exc:
        print(str(exc), file=sys.stderr)
        return exc.code if hasattr(exc, "code") else 1


def run(args: argparse.Namespace) -> int:
    if args.command in {None, "help"}:
        print("reactorctl commands: status, inspect, docs, checkpoint, journal, forecast, access, valve, pump, bus, battery, alarm, cycle, stabilize")
        return 0

    state = load_state()

    if args.command == "status":
        payload = status_json(state)
        try:
            payload["journal_head_hash"] = journal.verify_chain()
        except ReactorError:
            payload["journal_head_hash"] = None
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(f"mode={payload['mode']} pressure={payload['pressure_bar']}bar battery={payload['battery_charge_pct']}%")
        return 0

    if args.command == "inspect":
        key = args.subsystem if hasattr(args, "subsystem") else None
        section = {
            "coolant": state.get("coolant"),
            "power": state.get("power"),
            "pressure": state.get("pressure"),
            "thermal": state.get("thermal"),
            "access": state.get("access"),
            "alarms": state.get("alarms"),
        }.get(args.subsystem, {})
        print(json.dumps(section, indent=2, sort_keys=True))
        return 0

    if args.command == "docs":
        path = docs_dir() / f"{args.topic}.md"
        if not path.exists():
            raise ReactorError(f"unknown docs topic {args.topic}")
        print(path.read_text(encoding="utf-8"))
        return 0

    if args.command == "checkpoint":
        if args.checkpoint_cmd == "show":
            print(json.dumps(checkpoints.load_checkpoint(), indent=2))
            return 0
        if args.checkpoint_cmd == "verify":
            checkpoints.verify()
            print("checkpoint verify: OK")
            return 0
        if args.checkpoint_cmd == "recover":
            dispatch(state, "checkpoint.recover", {})
            return 0

    if args.command == "journal":
        if args.journal_cmd == "verify":
            journal.verify_chain()
            print("journal verify: OK")
            return 0
        entries = journal.load_entries()
        if args.journal_cmd == "tail":
            for line in entries[-5:]:
                print(json.dumps(line, sort_keys=True))
            return 0
        for line in entries:
            print(json.dumps(line, sort_keys=True))
        return 0

    if args.command == "forecast":
        print(json.dumps(forecast(state, args.cycles), indent=2))
        return 0

    if args.command == "access":
        if args.access_cmd == "clues":
            clues = {
                "boot_log": (home() / "seed" / "boot-events.log").read_text(encoding="utf-8").strip().splitlines()[-3:],
                "shift_b": (home() / "notes" / "shift-b.txt").read_text(encoding="utf-8").strip().splitlines()[-2:],
                "console": (home() / "notes" / "damaged-console.txt").read_text(encoding="utf-8").strip().splitlines()[-2:],
            }
            print(json.dumps(clues, indent=2))
            return 0
        if args.access_cmd == "unlock":
            dispatch(state, "access.unlock", {"token": args.token})
            return 0

    if args.command == "valve":
        loop_id = "loop_a" if "loop_a" in args.id else "loop_b"
        dispatch(state, "valve.set", {"id": args.id, "value": args.value})
        return 0

    if args.command == "pump":
        dispatch(state, "pump.set", {"id": args.id, "mode": args.mode})
        return 0

    if args.command == "bus":
        if args.action == "transfer":
            dispatch(state, "bus.transfer", {"load": args.arg1, "to_bus": args.arg2})
        elif args.action == "sync":
            dispatch(state, "bus.sync", {"bus": args.arg1})
        elif args.action == "setpoint":
            dispatch(state, "bus.setpoint", {"bus": args.arg1, "kw": args.arg2})
        return 0

    if args.command == "battery":
        dispatch(state, "battery.mode", {"mode": args.mode})
        return 0

    if args.command == "pressure":
        if args.action == "recirculation":
            enabled = args.value == "on"
            dispatch(state, "pressure.recirculation", {"enabled": enabled})
        elif args.action == "condenser":
            enabled = args.value == "on"
            dispatch(state, "pressure.condenser", {"enabled": enabled})
        elif args.action == "relief":
            dispatch(state, "pressure.relief", {})
        return 0

    if args.command == "alarm":
        if args.action == "list":
            print(json.dumps(state.get("alarms", []), indent=2))
            return 0
        if args.action == "ack":
            dispatch(state, "alarm.ack", {"code": args.code})
        elif args.action == "clear":
            dispatch(state, "alarm.clear", {"code": args.code})
        return 0

    if args.command == "cycle":
        for _ in range(args.count):
            state = load_state()
            if state.get("mode") == "STABLE":
                state["stable_hold_cycles"] = state.get("stable_hold_cycles", 0) + 1
                save_state(state)
            dispatch(state, "cycle.commit", {})
        return 0

    if args.command == "stabilize":
        dispatch(state, "stabilize.commit", {})
        if not stable_predicate(load_state()):
            raise InterlockError("stabilization failed")
        print("reactor stabilized")
        return 0

    raise ReactorError("unknown command")
