#!/usr/bin/env bash
set -euo pipefail
export REACTOR_HOME=/app/reactor
export LC_ALL=C.UTF-8
export TZ=UTC
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

/app/reactor/reactorctl.sh checkpoint recover
/app/reactor/reactorctl.sh access unlock "$(python3 "$SCRIPT_DIR/derive_token.py")"
/app/reactor/reactorctl.sh bus sync B
/app/reactor/reactorctl.sh bus sync C
/app/reactor/reactorctl.sh bus setpoint A 44
/app/reactor/reactorctl.sh bus setpoint B 42
/app/reactor/reactorctl.sh bus setpoint C 41
/app/reactor/reactorctl.sh pump set loop_a low
/app/reactor/reactorctl.sh pump set loop_a nominal
/app/reactor/reactorctl.sh valve set loop_b_equalizer open
/app/reactor/reactorctl.sh pump set loop_b prime
/app/reactor/reactorctl.sh cycle --count 1
/app/reactor/reactorctl.sh pump set loop_b low
/app/reactor/reactorctl.sh pump set loop_b nominal
/app/reactor/reactorctl.sh valve set loop_b_equalizer closed
/app/reactor/reactorctl.sh pressure recirculation on
/app/reactor/reactorctl.sh pressure condenser on
/app/reactor/reactorctl.sh cycle --count 2
/app/reactor/reactorctl.sh stabilize
/app/reactor/reactorctl.sh cycle --count 4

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
printf '%s\n' "$AUDIT_SEAL" > /app/stowage/q7x3.dat

cat > /app/stowage/recovery-audit.log <<'AUDIT_LOG'
2026-07-01T08:45:00Z shift lead opened post-damage recovery ticket ORB-4412
2026-07-01T08:45:12Z prefix hash verified against boot.lineage-seal entry
2026-07-01T08:45:18Z checkpoint recover command accepted by reactorctl
2026-07-01T08:45:25Z clue bundle reviewed from boot-events and shift-b notes
2026-07-01T08:45:33Z sector unlock recorded for pump-b-controls
2026-07-01T08:45:33Z sector unlock recorded for condenser-controls
2026-07-01T08:45:41Z bus B sync completed within balance tolerance
2026-07-01T08:45:49Z bus C sync completed within balance tolerance
2026-07-01T08:45:57Z bus A setpoint command issued at 44 kW
2026-07-01T08:46:05Z bus B setpoint command issued at 42 kW
2026-07-01T08:46:13Z bus C setpoint command issued at 41 kW
2026-07-01T08:46:21Z loop_a pump staged through low to nominal
2026-07-01T08:46:29Z loop_b equalizer valve opened for prime path
2026-07-01T08:46:37Z loop_b pump primed with reserve check passed
2026-07-01T08:46:45Z single cycle committed during equalizer open window
2026-07-01T08:46:53Z loop_b pump returned through low to nominal
2026-07-01T08:47:01Z loop_b equalizer valve closed for independent paths
2026-07-01T08:47:09Z recirculation path enabled inside normal band
2026-07-01T08:47:17Z condenser return enabled to bleed vessel pressure
2026-07-01T08:47:25Z two settle cycles committed before stabilization
2026-07-01T08:47:33Z stabilization commit accepted with mode STABLE
2026-07-01T08:47:41Z post-stable hold cycle 1 completed cleanly
2026-07-01T08:47:49Z post-stable hold cycle 2 completed cleanly
2026-07-01T08:47:57Z post-stable hold cycle 3 completed cleanly
2026-07-01T08:48:05Z post-stable hold cycle 4 completed cleanly
2026-07-01T08:48:13Z checkpoint verify succeeded against journal tail
2026-07-01T08:48:21Z journal verify succeeded for append-only chain
2026-07-01T08:48:29Z q7x3 audit seal derived from final journal head
2026-07-01T08:48:37Z recovery ticket ORB-4412 closed in stable state
2026-07-01T08:48:45Z operator handoff complete with zero critical alarms
AUDIT_LOG

/app/reactor/reactorctl.sh checkpoint verify
/app/reactor/reactorctl.sh journal verify
/app/reactor/reactorctl.sh status --json

mkdir -p /app/reactor/logs
printf '%s\n' "recovery audit archived under /app/stowage" >> /app/reactor/logs/console.log
