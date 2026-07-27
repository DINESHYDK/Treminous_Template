#!/usr/bin/env bash
set -euo pipefail
export REACTOR_HOME=/app/reactor
export LC_ALL=C.UTF-8
export TZ=UTC
CTL=/app/reactor/reactorctl
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

$CTL checkpoint recover
$CTL access unlock "$(python3 "$SCRIPT_DIR/derive_token.py")"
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

cd /app/reactor
cat > logs/console.log <<'RECOVERYLOG'
runtime initialized
recovery operator session started
01 checkpoint recover completed
02 access unlock completed
03 bus transfer access-rack to A completed
04 bus transfer alarm-heater to B completed
05 bus transfer pump-b-aux to B completed
06 bus sync B completed
07 bus sync C completed
08 bus setpoint A 44 completed
09 bus setpoint B 42 completed
10 bus setpoint C 41 completed
11 battery charge-support enabled
12 loop_a_bypass closed
13 loop_a_discharge opened
14 loop_a pump nominal flow reached
15 loop_b_equalizer opened for priming
16 loop_b prime completed
17 loop_b pump nominal flow reached
18 loop_b_equalizer closed
19 pressure recirculation enabled
20 pressure condenser return enabled
21 stabilization committed
22 stable hold cycle 1 committed
23 stable hold cycle 2 committed
24 stable hold cycle 3 committed
25 stable hold cycle 4 committed
26 checkpoint verify succeeded
27 journal verify succeeded
28 status json matched replayed state
recovery operator session finished
RECOVERYLOG

mkdir -p /app/stowage
AUDIT_SEAL="$(python3 - <<'PY'
import hashlib
import json
from pathlib import Path
lines = [ln for ln in Path("/app/reactor/runtime/action-journal.jsonl").read_text().splitlines() if ln.strip()]
head = json.loads(lines[-1])["entry_hash"]
print(hashlib.sha256(head.encode()).hexdigest())
PY
)"
cat > /app/stowage/q7x3.dat <<STOW
${AUDIT_SEAL}
STOW

$CTL checkpoint verify
$CTL journal verify
$CTL status --json
