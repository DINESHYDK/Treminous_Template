#!/usr/bin/env bash
set -euo pipefail
export REACTOR_HOME=/app/reactor
export LC_ALL=C.UTF-8
export TZ=UTC
CTL=/app/reactor/reactorctl

$CTL checkpoint recover
TOKEN=$(
python3 - <<'PY'
import hashlib, re
from pathlib import Path
root = Path("/app/reactor")
boot = (root / "seed" / "boot-events.log").read_text()
shift = (root / "notes" / "shift-b.txt").read_text()
console = (root / "notes" / "damaged-console.txt").read_text()
rack = re.search(r"RACK-([A-Z0-9]+)", boot).group(1)
phase = re.search(r"phase word for recovery:\s*(\S+)", shift, re.I).group(1).upper()
seed = re.search(r"checksum seed:\s*(\S+)", console, re.I).group(1)
digest = hashlib.sha256(f"{rack}:{phase}:{seed}".encode()).hexdigest()[:4].upper()
print(f"REC-{rack}-{phase}-{digest}")
PY
)
$CTL access unlock "$TOKEN"
$CTL bus transfer access-rack A
$CTL bus transfer alarm-heater B
$CTL bus transfer pump-b-aux B
$CTL bus sync B
$CTL bus sync C
$CTL bus setpoint A 44
$CTL bus setpoint B 42
$CTL bus setpoint C 41
$CTL battery charge-support
$CTL valve set loop_a_bypass closed
$CTL valve set loop_a_discharge open
$CTL pump set loop_a low
$CTL pump set loop_a nominal
$CTL valve set loop_b_equalizer open
$CTL pump set loop_b prime
$CTL cycle --count 1
$CTL pump set loop_b low
$CTL pump set loop_b nominal
$CTL valve set loop_b_equalizer closed
$CTL pressure recirculation on
$CTL pressure condenser on
$CTL cycle --count 2
$CTL stabilize
$CTL cycle --count 4
$CTL checkpoint verify
$CTL journal verify
$CTL status --json
