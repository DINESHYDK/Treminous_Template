from __future__ import annotations

from typing import Any


def list_alarms(state: dict[str, Any]) -> list[dict[str, Any]]:
    return list(state.get("alarms", []))


def raise_alarm(state: dict[str, Any], code: str, severity: str, latched: bool = False) -> None:
    alarms = state.setdefault("alarms", [])
    for alarm in alarms:
        if alarm["code"] == code and alarm.get("active"):
            return
    alarms.append({"code": code, "severity": severity, "active": True, "latched": latched})


def clear_alarm(state: dict[str, Any], code: str) -> None:
    for alarm in state.get("alarms", []):
        if alarm["code"] == code and alarm.get("active"):
            if alarm.get("latched"):
                raise __import__("reactorctl.errors", fromlist=["InterlockError"]).InterlockError(
                    "alarm {} is latched".format(code)
                )
            alarm["active"] = False


def ack_alarm(state: dict[str, Any], code: str) -> None:
    for alarm in state.get("alarms", []):
        if alarm["code"] == code:
            alarm["acked"] = True


def has_critical(state: dict[str, Any]) -> bool:
    for alarm in state.get("alarms", []):
        if alarm.get("severity") == "CRITICAL" and (alarm.get("active") or alarm.get("latched")):
            return True
    return False
