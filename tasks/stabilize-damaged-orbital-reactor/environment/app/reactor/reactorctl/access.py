from __future__ import annotations

import hashlib
import re
from typing import Any

from reactorctl.errors import InterlockError
from reactorctl.paths import home


def derive_token() -> str:
    boot = (home() / "seed" / "boot-events.log").read_text(encoding="utf-8")
    shift_b = (home() / "notes" / "shift-b.txt").read_text(encoding="utf-8")
    console = (home() / "notes" / "damaged-console.txt").read_text(encoding="utf-8")
    rack_match = re.search(r"RACK-([A-Z0-9]+)", boot)
    phase_match = re.search(r"phase word for recovery:\s*(\S+)", shift_b, re.IGNORECASE)
    seed_match = re.search(r"checksum seed:\s*(\S+)", console, re.IGNORECASE)
    if not (rack_match and phase_match and seed_match):
        raise InterlockError("insufficient clues to derive recovery token")
    rack = rack_match.group(1)
    phase = phase_match.group(1).upper()
    seed = seed_match.group(1)
    digest = hashlib.sha256(f"{rack}:{phase}:{seed}".encode()).hexdigest()[:4].upper()
    return f"REC-{rack}-{phase}-{digest}"


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def validate_format(token: str) -> bool:
    return bool(re.fullmatch(r"REC-[A-Z0-9]+-[A-Z0-9]+-[A-F0-9]{4}", token))


def unlock(state: dict[str, Any], token: str) -> None:
    if not validate_format(token):
        raise InterlockError("recovery token format invalid")
    expected = derive_token()
    if token != expected:
        raise InterlockError("recovery token rejected")
    state.setdefault("access", {})["unlocked"] = ["pump-b-controls", "condenser-controls"]
    state["access"]["token_digest"] = token_digest(token)
