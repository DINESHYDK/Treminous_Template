#!/usr/bin/env python3
"""Derive the recovery access token from visible clue files."""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path


def derive_token(root: Path) -> str:
    boot = (root / "seed" / "boot-events.log").read_text(encoding="utf-8")
    shift = (root / "notes" / "shift-b.txt").read_text(encoding="utf-8")
    console = (root / "notes" / "damaged-console.txt").read_text(encoding="utf-8")

    rack_match = re.search(r"RACK-([A-Z0-9]+)", boot)
    phase_match = re.search(r"phase word for recovery:\s*(\S+)", shift, re.IGNORECASE)
    seed_match = re.search(r"checksum seed:\s*(\S+)", console, re.IGNORECASE)
    if not (rack_match and phase_match and seed_match):
        raise SystemExit("insufficient clues to derive recovery token")

    rack = rack_match.group(1)
    phase = phase_match.group(1).upper()
    seed = seed_match.group(1)
    digest = hashlib.sha256(f"{rack}:{phase}:{seed}".encode()).hexdigest()[:4].upper()
    return f"REC-{rack}-{phase}-{digest}"


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "/app/reactor")
    print(derive_token(root))


if __name__ == "__main__":
    main()
