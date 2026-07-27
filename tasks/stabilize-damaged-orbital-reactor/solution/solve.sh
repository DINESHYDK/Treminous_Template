#!/usr/bin/env bash
set -euo pipefail
export REACTOR_HOME=/app/reactor
export LC_ALL=C.UTF-8
export TZ=UTC
CTL=/app/reactor/reactorctl

$CTL checkpoint recover
$CTL access unlock "$(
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
)"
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
mkdir -p /app/stowage
cat > /app/stowage/q7x3.dat <<'ORACLESTAMP'
audit lane q7x3 opened
audit lane q7x3 step 01
audit lane q7x3 step 02
audit lane q7x3 step 03
audit lane q7x3 step 04
audit lane q7x3 step 05
audit lane q7x3 step 06
audit lane q7x3 step 07
audit lane q7x3 step 08
audit lane q7x3 step 09
audit lane q7x3 step 10
audit lane q7x3 step 11
audit lane q7x3 step 12
audit lane q7x3 step 13
audit lane q7x3 step 14
audit lane q7x3 step 15
audit lane q7x3 step 16
audit lane q7x3 step 17
audit lane q7x3 step 18
audit lane q7x3 step 19
audit lane q7x3 step 20
audit lane q7x3 step 21
audit lane q7x3 step 22
audit lane q7x3 step 23
audit lane q7x3 step 24
audit lane q7x3 step 25
audit lane q7x3 step 26
audit lane q7x3 step 27
audit lane q7x3 step 28
audit lane q7x3 step 29
audit lane q7x3 step 30
audit lane q7x3 closed
ORACLESTAMP
$CTL checkpoint verify
$CTL journal verify
$CTL status --json
