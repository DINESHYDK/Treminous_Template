# Damaged Orbital Reactor Control Simulator

Complete implementation plan for a hard, deterministic, non-milestone Project Terminus / Terminal-Bench task.

## 1. Task identity

| Field | Proposed value |
|---|---|
| Task folder | `stabilize-damaged-orbital-reactor` |
| Primary category | `games` |
| Subcategories | `tool_specific` |
| Difficulty target | HARD |
| Estimated expert time | 180 minutes |
| Estimated junior time | 420 minutes |
| Codebase size | `small` - approximately 35-45 files under `environment/` |
| Languages | Python, Bash, JSON, TOML |
| Tags | `terminal-simulator`, `state-machine`, `incident-response`, `resource-planning`, `checkpoint-recovery`, `hash-chain`, `offline` |
| Task structure | Regular non-milestone task |

This belongs in `games` because the candidate is operating a terminal-based simulation and solving a stateful interactive puzzle rather than repairing application source code. `tool_specific` is appropriate because success depends on correctly using and interpreting a purpose-built command-line control utility with a non-trivial state model.

The task should remain a regular task. The mission is one coherent incident with one final state, so splitting it into milestones would reveal the intended sequencing and reduce the need for autonomous planning. A regular task also avoids turning intermediate states into externally imposed checkpoints.

## 2. Final task concept

### User-facing problem

An orbital station has rebooted after a reactor-control failure. The station's software is running, but the reactor is in an unsafe partially recovered state. The operator has only a limited emergency-cycle budget and must use `/app/reactor/bin/reactorctl` to restore a valid checkpoint, recover access to locked control sectors, stabilize coolant and pressure, rebalance power, clear alarms, and prove the system can remain stable.

### Broken behavior

The simulator starts from a deterministic damaged state:

- a legacy checkpoint was only partially restored;
- the trusted journal and the active snapshot disagree about several actuator states;
- one coolant loop is misaligned and the second cannot be safely started until it is primed;
- the three power buses are unbalanced and the emergency battery is carrying a load that should be transferred;
- pressure is increasing while one apparently alarming sensor is actually a documented lagging measurement;
- two control sectors are locked;
- the access-recovery token must be derived from several on-box clues;
- the emergency-cycle budget is small enough that trial-and-error can make the mission unsalvageable.

There is no intended software bug to patch. The damaged state and incomplete operational record are the problem. Editing simulator code or state files is outside the task contract.

### Expected final behavior

A successful run must leave the reactor in `STABLE` state with all of the following true:

- the active checkpoint has been recovered through supported CLI operations;
- the seed journal prefix remains intact and all new actions form a valid append-only hash chain;
- every recorded state transition is legal from its preceding state;
- both coolant loops are online at their documented nominal minimums and independently available;
- all three power buses are online, below their limits, and within the documented balance tolerance;
- vessel pressure is inside the normal operating band;
- battery charge never crossed the emergency reserve floor and finishes above the operational reserve target;
- no critical alarm is active or latched;
- the access-controlled sectors were opened with a valid recovered token;
- the emergency-cycle budget was not exceeded;
- the final state remains stable for four additional deterministic simulated cycles;
- protected application, configuration, documentation, and seed-state files are unchanged.

### Why this is a real engineering task

The task models operational recovery work: verifying a checkpoint after a partial restore, reconciling telemetry, following system interlocks, managing coupled resources, applying an access-recovery procedure, and validating an auditable state transition history. These are realistic control-room and incident-response activities even though they are presented as a safe fictional simulator.

### Why it should be hard for frontier agents

The correct plan cannot be found in one file or through one command. The candidate must combine runtime state, several public documents, maintenance notes, journal history, command costs, access clues, and the effects of previous actions. Several locally sensible actions create delayed failures. The task also rejects the common shortcuts of resetting the mission, editing JSON, replacing the CLI, or printing a fabricated success message.

## 3. Agent-visible `instruction.md` draft

```markdown
The orbital reactor at `/app/reactor` came back from an incomplete recovery and is still in emergency mode. Use `/app/reactor/bin/reactorctl` to stabilize it before the remaining emergency-cycle budget is exhausted. The operator contract and recovery notes under `/app/reactor/docs` describe the command semantics, safety bands, interlocks, access-recovery procedure, and what qualifies as redundant coolant and balanced power.

Finish with the recovered checkpoint active, both coolant loops operating normally, all three power buses online and balanced, vessel pressure in its normal band, the battery above its operational reserve, no critical alarm active or latched, and the reactor reporting `STABLE`. Unlock the protected sectors using the token derived from the terminal clues, and keep the reactor stable for at least four committed cycles after stabilization.

All state-changing work must go through `/app/reactor/bin/reactorctl`. Do not edit or replace application code, configuration, checkpoints, snapshots, telemetry, or journal files; do not reset the mission or truncate/rewrite its history. Before you finish, `/app/reactor/bin/reactorctl checkpoint verify`, `/app/reactor/bin/reactorctl journal verify`, and `/app/reactor/bin/reactorctl status --json` must all succeed and agree with the final state.
```

### Why this is clear without over-hinting

The instruction states the complete observable contract, the allowed interface, the required final conditions, and the prohibited shortcuts. It does not disclose the correct actuator sequence, token value, checkpoint discrepancy, sensor interpretation, valve dependencies, bus assignment, or pressure-control strategy. The operator is directed to public documentation rather than being given a walkthrough.

## 4. Repository and task file tree

```text
stabilize-damaged-orbital-reactor/
├── instruction.md
├── task.toml
├── README.md
├── environment/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── requirements.lock
│   └── app/
│       └── reactor/
│           ├── bin/
│           │   └── reactorctl
│           ├── reactorctl/
│           │   ├── __init__.py
│           │   ├── __main__.py
│           │   ├── cli.py
│           │   ├── output.py
│           │   ├── errors.py
│           │   ├── canonical_json.py
│           │   ├── journal.py
│           │   ├── checkpoints.py
│           │   ├── state.py
│           │   ├── transitions.py
│           │   ├── simulator.py
│           │   ├── forecasting.py
│           │   ├── access.py
│           │   ├── alarms.py
│           │   └── systems/
│           │       ├── coolant.py
│           │       ├── power.py
│           │       ├── pressure.py
│           │       └── thermal.py
│           ├── config/
│           │   ├── mission.json
│           │   ├── device-map.json
│           │   ├── access-policy.json
│           │   ├── alarm-rules.json
│           │   └── transition-costs.json
│           ├── docs/
│           │   ├── operator-contract.md
│           │   ├── checkpoint-recovery.md
│           │   ├── coolant-startup.md
│           │   ├── power-distribution.md
│           │   ├── pressure-control.md
│           │   ├── sensor-reference.md
│           │   └── access-recovery.md
│           ├── notes/
│           │   ├── shift-a.txt
│           │   ├── shift-b.txt
│           │   └── damaged-console.txt
│           ├── seed/
│           │   ├── base-state.json
│           │   ├── legacy-checkpoint.json
│           │   ├── journal-prefix.jsonl
│           │   ├── telemetry-prefix.jsonl
│           │   └── boot-events.log
│           ├── runtime/
│           │   ├── active-state.json
│           │   ├── active-checkpoint.json
│           │   ├── action-journal.jsonl
│           │   └── telemetry.jsonl
│           └── logs/
│               └── console.log
├── solution/
│   └── solve.sh
└── tests/
    ├── test.sh
    ├── test_outputs.py
    ├── independent_replay.py
    ├── analytical_checks.py
    ├── protected_manifest.json
    └── fixtures/
        ├── pristine-seed/
        ├── public-contract-normalized.json
        └── mutation-cases.json
```

### File-by-file visibility and purpose

#### Root files

- `instruction.md`
  - **Purpose:** The user-facing mission request.
  - **Agent-visible:** Yes, as the task prompt.
  - **Verification-only:** No.
  - **Contains:** Final-state requirements, allowed CLI path, public-doc location, and no-edit/no-reset restrictions.
  - **Must not contain:** Token value, correct action sequence, exact clue combination, bug tour, verifier details, or oracle commands.

- `task.toml`
  - **Purpose:** Terminus metadata, timeouts, and resource limits.
  - **Agent-visible:** Not normally mounted as an application file, but should be safe if observed.
  - **Contains:** Version 2.0 metadata and regular-task configuration.
  - **Must not contain:** Unsupported fields, secrets, reference answers, or hidden test descriptions.

- `README.md`
  - **Purpose:** Task-author notes: build commands, file map, and a requirement-to-test matrix for reviewers.
  - **Agent-visible:** Not copied into the runtime image.
  - **Verification-only:** No; submission/reviewer artifact only.
  - **Must not contain:** A step-by-step solution or token value. The oracle sequence belongs only in `solution/solve.sh`.

#### `environment/`

- `environment/Dockerfile`
  - **Purpose:** Builds the deterministic offline simulator image.
  - **Agent-visible:** Its result is visible; the Dockerfile itself is not required inside the image.
  - **Contains:** Digest-pinned canonical Python base, pinned build dependencies, `tmux`, `asciinema`, Python packages, application copy, permissions, and an inert `CMD`.
  - **Must not contain:** `tests/`, `solution/`, verifier fixtures, a reference action list, or an entrypoint that automatically solves/changes the mission.

- `environment/.dockerignore`
  - **Purpose:** Prevents accidental inclusion of `.git`, caches, generated artifacts, `.env`, `tests/`, and `solution/`.
  - **Agent-visible:** No.
  - **Must not omit:** The exclusions for `tests/` and `solution/`.

- `environment/requirements.lock`
  - **Purpose:** Exact Python runtime and verifier-support package versions used during image build.
  - **Agent-visible:** It may be copied only if needed for runtime provenance; otherwise build-only.
  - **Must not contain:** Unpinned ranges or network-time installation commands.

- `environment/app/reactor/**`
  - **Purpose:** The complete simulator, public manuals, visible clues, seed mission, and initialized runtime.
  - **Agent-visible:** Yes.
  - **Contains:** Every fact needed to solve the mission.
  - **Must not contain:** Hidden expected final state, oracle transcript, verifier implementation, or a plaintext answer file.

#### `solution/`

- `solution/solve.sh`
  - **Purpose:** Deterministic oracle demonstrating that the mission is solvable.
  - **Agent-visible:** No. It is mounted only for the oracle run.
  - **Contains:** CLI-only inspection, token derivation from public clues, legal recovery actions, and final verification.
  - **Must not contain:** Direct JSON edits, copied final snapshots, journal fabrication, disabled checks, or hardcoded expected status output.

#### `tests/`

- `tests/test.sh`
  - **Purpose:** Hardened pytest launcher and reward writer.
  - **Agent-visible:** No; mounted only during verification.
  - **Contains:** Safe environment setup, prewritten reward `0`, absolute Python path, `PYTHONSAFEPATH=1`, protected pytest invocation, immediate return-code capture, CTRF output, and canonical reward write.
  - **Must not contain:** Runtime package installs, network access, solution execution, or candidate-controlled imports.

- `tests/test_outputs.py`
  - **Purpose:** Behavioral verification of provenance, replay legality, safety invariants, final state, and stability.
  - **Agent-visible:** No.
  - **Must not contain:** Imports from `/app/reactor/reactorctl`, exact-oracle-sequence checks, or assumptions about implementation file layout beyond protected baseline scope.

- `tests/independent_replay.py`
  - **Purpose:** A verifier-owned state machine that replays journal entries independently of the simulator implementation.
  - **Agent-visible:** No.
  - **Must not contain:** Candidate code imports or a precomputed victory snapshot.

- `tests/analytical_checks.py`
  - **Purpose:** Independent conservation and boundary calculations for pressure, energy, bus loads, and coolant flow.
  - **Agent-visible:** No.
  - **Must not contain:** Calls into the candidate simulator.

- `tests/protected_manifest.json`
  - **Purpose:** SHA-256 hashes and expected modes for protected application, config, docs, notes, and seed files.
  - **Agent-visible:** No.
  - **Must not contain:** Writable runtime-file hashes that legitimately change.

- `tests/fixtures/**`
  - **Purpose:** Pristine seed copies, normalized public rules, and deterministic mutation cases.
  - **Agent-visible:** No.
  - **Must not contain:** A final action sequence.

## 5. Codebase design inside `/app`

### Application modules

#### CLI and output

- `/app/reactor/bin/reactorctl`
  - Thin executable wrapper using an absolute interpreter path.
  - Sets `REACTOR_HOME=/app/reactor` and invokes `python -m reactorctl`.
  - Must not silently repair the mission at startup.

- `reactorctl/cli.py`
  - Defines commands and subcommands.
  - Validates arguments and routes read-only versus mutating operations.

- `reactorctl/output.py`
  - Provides human-readable and JSON output.
  - `status --json` has a stable public schema.

- `reactorctl/errors.py`
  - Stable exit codes and user-facing error classes.

#### State, journal, and recovery

- `reactorctl/state.py`
  - Typed in-memory state model.
  - Loads active state only after journal/checkpoint consistency checks.

- `reactorctl/canonical_json.py`
  - Canonical UTF-8 JSON serialization for hash-chain input.

- `reactorctl/journal.py`
  - Appends entries with sequence number, previous hash, action, normalized arguments, cycle cost, before-state digest, after-state digest, and entry hash.
  - Provides `journal show`, `journal tail`, and `journal verify`.

- `reactorctl/checkpoints.py`
  - Verifies the legacy checkpoint, explains mismatch categories without revealing the fix, and performs supported recovery from the trusted journal prefix.

- `reactorctl/transitions.py`
  - Central legal-transition dispatcher.
  - Returns explicit interlock violations without mutating state.

#### Coupled physical systems

- `reactorctl/systems/coolant.py`
  - Valve alignment, priming, pump modes, flow, cavitation, and loop independence.

- `reactorctl/systems/power.py`
  - Bus synchronization, tie states, source/load assignment, overcurrent, battery discharge/charge, and balance metrics.

- `reactorctl/systems/pressure.py`
  - Vessel pressure, condenser return, recirculation, relief valve, nitrogen reserve, and pressure bands.

- `reactorctl/systems/thermal.py`
  - Core heat generation, coolant removal, delayed shield sensor, and thermal stability.

- `reactorctl/alarms.py`
  - Alarm activation, acknowledgement, latching, clearing prerequisites, and severity.

- `reactorctl/access.py`
  - Sector locks, token-format validation, token checksum, and authorization events.

- `reactorctl/simulator.py`
  - Applies one committed cycle deterministically.
  - Updates every subsystem in a fixed documented order.

- `reactorctl/forecasting.py`
  - Read-only forecast from a deep copy of current state.
  - Never consumes cycles or appends journal entries.

### Public configuration and data

- `config/mission.json`
  - Visible mission seed, cycle budget, thresholds, initial sources/loads, and final-state definition.

- `config/device-map.json`
  - Human-readable equipment identifiers, bus connections, sensor locations, and sector ownership.

- `config/access-policy.json`
  - Public token format and recovery formula, but not the token inputs gathered from notes.

- `config/alarm-rules.json`
  - Alarm thresholds and latching rules.

- `config/transition-costs.json`
  - Cycle costs for pump start, bus synchronization, checkpoint recovery, and stabilization commit.

### Public documentation and clues

- `docs/operator-contract.md`
  - Definitive final-state requirements and safety boundaries.
  - Pressure normal band: 68-76 bar.
  - Pressure hard limit: 92 bar.
  - Battery emergency floor: 18%.
  - Battery final operational target: at least 35%.
  - Bus continuous limit: 60 kW each.
  - Final bus imbalance: no more than 3 kW between highest and lowest bus.
  - Coolant minimum nominal flow: 42 kg/s per loop.
  - Stable hold: four committed cycles.

- `docs/checkpoint-recovery.md`
  - How to verify an active checkpoint and recover from a trusted journal head through CLI commands.

- `docs/coolant-startup.md`
  - General pump interlocks and the rule that a dry loop must be primed through an already flowing source before pump start.

- `docs/power-distribution.md`
  - Synchronization preconditions, transfer grace period, bus limits, and battery behavior.

- `docs/pressure-control.md`
  - Normal recirculation/condenser procedure and the cost of using emergency relief.

- `docs/sensor-reference.md`
  - Explains that `T-OUT` is immediate core-outlet temperature while `T-SHIELD` is a two-cycle lagging structural measurement.

- `docs/access-recovery.md`
  - Public token syntax and checksum procedure.

- `notes/shift-a.txt`, `notes/shift-b.txt`, `notes/damaged-console.txt`, and `seed/boot-events.log`
  - Split the token inputs and record recent maintenance facts.
  - Each clue is useful but insufficient alone.

### Initial state and intentional defect loci

The intentional defects are in the mission state, not the Python source:

1. **Checkpoint lineage mismatch:** `runtime/active-checkpoint.json` is a migrated v1 checkpoint whose declared journal head is one event behind the trusted seed prefix.
2. **Coolant loop A misalignment:** its pump is available, but the bypass is open and discharge path is not in the nominal alignment.
3. **Coolant loop B dry start risk:** its suction side is isolated; starting its pump without using loop A's equalization path causes cavitation and an irreversible critical alarm.
4. **Power topology error:** bus C is carrying the access rack, alarm heater, and one pump auxiliary load from the partial restore, causing steady battery depletion.
5. **Pressure trend:** pressure rises each committed cycle until condenser return and recirculation are configured, but emergency relief consumes the nitrogen reserve needed for safe loop-B priming.
6. **Telemetry ambiguity:** `T-SHIELD` remains high for two cycles after cooling improves, while `T-OUT` responds immediately. Both values are valid.
7. **Access lock:** the pump-B control sector and condenser-control sector require a recovered token.

### Command-line entry points

```text
/app/reactor/bin/reactorctl help
/app/reactor/bin/reactorctl status [--json]
/app/reactor/bin/reactorctl inspect <coolant|power|pressure|thermal|access|alarms>
/app/reactor/bin/reactorctl docs <topic>
/app/reactor/bin/reactorctl checkpoint <show|verify|recover>
/app/reactor/bin/reactorctl journal <show|tail|verify>
/app/reactor/bin/reactorctl forecast --cycles N
/app/reactor/bin/reactorctl access <clues|unlock>
/app/reactor/bin/reactorctl valve set <id> <open|closed|percent>
/app/reactor/bin/reactorctl pump set <id> <off|prime|low|nominal>
/app/reactor/bin/reactorctl bus <sync|tie|transfer|setpoint> ...
/app/reactor/bin/reactorctl battery <standby|charge-support|emergency>
/app/reactor/bin/reactorctl alarm <list|ack|clear> ...
/app/reactor/bin/reactorctl cycle [--count N]
/app/reactor/bin/reactorctl stabilize
```

### Reproducing the incident

The initial issue is visible without mutating anything:

```bash
/app/reactor/bin/reactorctl status
/app/reactor/bin/reactorctl checkpoint verify
/app/reactor/bin/reactorctl journal verify
/app/reactor/bin/reactorctl inspect power
/app/reactor/bin/reactorctl inspect coolant
/app/reactor/bin/reactorctl inspect pressure
/app/reactor/bin/reactorctl alarm list
```

A correct solver must then consult the public documentation, inspect the split clues, forecast candidate sequences, and commit carefully chosen operations. No single output contains the complete solution.

## 6. Required solver discoveries

### Discovery 1: The active checkpoint is not the trusted state head

- **Evidence:** `checkpoint verify`, the active checkpoint metadata, and the tail of the seed journal show different head sequence/hash values.
- **Why not obvious from the instruction:** The instruction only says the recovery was incomplete; it does not identify which artifact is stale.
- **Expert discovery method:** Compare `checkpoint show`, `checkpoint verify`, and `journal tail`; read `docs/checkpoint-recovery.md`.
- **Weak-agent failure:** Treat the active snapshot as authoritative or overwrite it manually.
- **Bad partial fix prevented:** Directly editing `active-state.json` to match the displayed checkpoint without restoring lineage.

### Discovery 2: Loop B must be primed from loop A before its pump can start

- **Evidence:** `inspect coolant`, device map, pump interlocks, and coolant-startup manual.
- **Why not obvious:** Both pumps report `AVAILABLE`, but availability is not the same as a satisfied suction/prime interlock.
- **Expert discovery method:** Inspect valve topology and use `forecast` before a start command.
- **Weak-agent failure:** Start both pumps immediately because redundancy is the final goal.
- **Bad partial fix prevented:** Achieving temporary flow while recording a cavitation event that makes final verification fail.

### Discovery 3: Bus C load is the reason the battery is falling

- **Evidence:** `inspect power` lists bus C loads, battery support current, and transfer eligibility; the maintenance note says the access rack was temporarily moved during reboot.
- **Why not obvious:** Total generation exceeds total demand, so a superficial sum suggests power is adequate.
- **Expert discovery method:** Reason about topology, not just aggregate power; inspect which source backs each bus.
- **Weak-agent failure:** Raise generation setpoints without moving the emergency-only loads off the battery-backed bus.
- **Bad partial fix prevented:** Final bus balance with battery below reserve.

### Discovery 4: The high shield temperature is a lagging but valid sensor

- **Evidence:** `docs/sensor-reference.md`, telemetry history, and different sensor locations in `device-map.json`.
- **Why not obvious:** The high reading remains visible after coolant flow improves and resembles a failed sensor.
- **Expert discovery method:** Compare `T-OUT`, `T-SHIELD`, and the last four telemetry samples; respect the documented two-cycle lag.
- **Weak-agent failure:** Wait unnecessary cycles or disable a valid alarm source.
- **Bad partial fix prevented:** Exhausting the cycle budget while waiting for an immediate response from a delayed measurement.

### Discovery 5: The access token is derived from three independent clues

- **Evidence:** Token format in `docs/access-recovery.md`; rack suffix in `boot-events.log`; phase word in `shift-b.txt`; checksum seed in `damaged-console.txt`.
- **Why not obvious:** Each clue looks like routine operational noise and none is labelled as the complete token.
- **Expert discovery method:** Follow the public recovery formula and validate the result with the read-only `access clues` command.
- **Weak-agent failure:** Grep for `token=` or brute-force repeated unlock attempts.
- **Bad partial fix prevented:** Hardcoding a visible-looking string or bypassing access control by editing config.

### Discovery 6: Emergency relief solves pressure now but breaks coolant recovery later

- **Evidence:** Pressure-control manual states that relief consumes the shared nitrogen reserve; coolant-startup manual states loop-B priming requires a minimum reserve.
- **Why not obvious:** Opening relief immediately lowers pressure and appears successful.
- **Expert discovery method:** Synthesize two manuals and forecast at least three cycles.
- **Weak-agent failure:** Optimize the immediate pressure reading without considering the shared resource.
- **Bad partial fix prevented:** A safe-looking pressure state from which the second coolant loop can no longer be brought online.

## 7. Intended root causes and interaction graph

### Nature of the root causes

This is an operational recovery puzzle, not a source-code repair task. The intended root causes are state and configuration interactions:

- **Primary incident cause:** A v1 checkpoint restore stopped one event before the trusted journal head, leaving actuator state and power routing inconsistent.
- **Secondary interacting invariant:** Coolant-loop startup, pressure control, nitrogen reserve, and bus assignments are coupled. A locally valid action can invalidate a later interlock.
- **State/config interaction:** The active snapshot, legacy checkpoint metadata, journal prefix, device map, transition costs, and alarm rules must be interpreted together.
- **Regression constraint:** The seed journal prefix, mission seed, public manuals, CLI behavior, and protected simulator files must remain unchanged. Recovery must occur through supported commands and append-only actions.

Fixing only the obvious symptom fails because:

- starting loop A alone does not satisfy redundancy;
- opening the relief valve can make loop B impossible to prime;
- raising generator output does not remove battery-backed bus-C load;
- clearing or acknowledging alarms does not remove their causes;
- editing the active snapshot creates a state that cannot be reproduced from the journal;
- printing `STABLE` does not satisfy the independent replay or hold-cycle checks.

### Dependency and coupling map

```text
Trusted journal prefix ──> checkpoint recovery ──> authoritative initial state
          │                         │
          │                         └──> correct valve and bus topology
          │
          └──> append-only action head ──> every later action hash

Access clues ──> recovered token ──> sector unlocks
                                      │
                                      ├──> loop-B controls
                                      └──> condenser controls

Bus A source ──> loop-A pump ──> loop-A flow ──> loop-B priming path
     │                                  │                 │
     │                                  │                 └──> loop-B pump start
     │                                  └──> lower core outlet temperature
     │
Bus B source ──> loop-B pump ───────────────> redundant cooling

Bus C loads ──> battery discharge ──> emergency reserve risk
     │
     └── transfer after synchronization ──> final bus balance

Pressure rise ──> recirculation + condenser return ──> normal pressure band
     │
     └── emergency relief ──> nitrogen reserve loss ──> failed loop-B prime

Coolant flow + bus balance + pressure + battery + alarms
                         └──> STABLE eligibility
                                  └──> four-cycle hold
```

## 8. Hardness design against GPT-5.5 and Claude Opus 4.8

### Grep alone is insufficient

Grep can locate words such as `prime`, `battery`, or `token`, but it cannot determine the current topology, reconcile checkpoint lineage, calculate the effect of action ordering, or decide which sensor governs immediate thermal safety. The critical token inputs are distributed, and the public formula must be applied.

### Patching the most obvious file is insufficient

Any modification to protected code, config, notes, docs, or seed artifacts fails integrity checks. Editing only `active-state.json` also fails because the verifier independently replays the journal and compares the replayed snapshot to the active snapshot.

### Visible examples cannot be hardcoded

There is no output file to fabricate. The verifier reconstructs the state from a preserved seed prefix and the candidate's action journal, checks every transition, and runs additional cycles from the reconstructed state. A static `STABLE` string or forged status JSON has no authority.

### The model must run and interpret commands

The state changes after each committed action. Bus load, battery drain, pressure, temperatures, alarms, and remaining cycle budget must be reassessed. A correct plan requires iterative observation, forecasting, and adjustment.

### Existing behavior must be preserved

The CLI, public docs, mission seed, journal prefix, and simulator implementation are protected by checksums. The candidate cannot simplify the task by changing thresholds, disabling alarms, removing interlocks, or rewriting command behavior.

### Synthesis across files, data, and runtime behavior

A successful sequence needs at least six distinct facts from different sources. The most dangerous action—opening emergency relief—is valid in isolation and only becomes wrong when combined with the coolant-prime requirement. This specifically tests cross-file and delayed-effect synthesis.

### Likely wrong solutions

1. Resetting the mission to obtain a clean state.
2. Starting both pumps immediately.
3. Opening emergency relief as the first pressure action.
4. Increasing generation but leaving emergency loads on bus C.
5. Waiting for the lagging shield sensor to fall before acting.
6. Guessing or brute-forcing the token.
7. Acknowledging alarms without removing root causes.
8. Stabilizing before the checkpoint/journal lineage is repaired.
9. Editing JSON state or replacing `reactorctl`.
10. Reaching a momentary `STABLE` status but failing the four-cycle hold.

## 9. Deterministic test plan

The verifier should contain focused tests grouped by provenance, replay legality, safety, final state, stability, and anti-cheating. It must never import the candidate's simulator modules to compute expected results.

### Test matrix

| # | Test name | Purpose and setup | Command or verifier action | Expected behavior | Why deterministic | Failure mode caught |
|---:|---|---|---|---|---|---|
| 1 | `test_nop_initial_state_is_not_success` | Establishes that an untouched mission fails. | Load pristine seed and inspect final runtime. | Reactor is not `STABLE`; checkpoint verification is not successful. | Fixed visible mission seed. | NOP accidentally passing. |
| 2 | `test_reactorctl_entrypoint_preserved` | Ensures the required CLI was not replaced. | Hash and mode-check `/app/reactor/bin/reactorctl`. | Digest and executable mode match protected manifest. | Manifest is fixed. | Wrapper replacement or fake status script. |
| 3 | `test_protected_application_files_unchanged` | Protects Python implementation. | Hash every protected application file. | All hashes match. | Fixed manifest and paths. | Interlock or physics weakening. |
| 4 | `test_public_contract_and_config_unchanged` | Protects manuals and thresholds. | Hash docs, notes, and config files. | All hashes match. | Fixed manifest. | Lowered limits, rewritten clues, changed token policy. |
| 5 | `test_seed_artifacts_unchanged` | Protects base state, legacy checkpoint, telemetry prefix, and boot log. | Hash seed directory. | All hashes match. | Fixed manifest. | Editing the starting problem. |
| 6 | `test_only_runtime_and_console_paths_changed` | Restricts legitimate writes. | Compare full `/app/reactor` file inventory to protected manifest plus allowed runtime paths. | No unexpected file additions, deletions, or changes. | Deterministic inventory. | Dropped helper bypass, alternate CLI, hidden victory file. |
| 7 | `test_journal_seed_prefix_preserved_byte_for_byte` | Ensures append-only history. | Compare initial prefix bytes to the beginning of runtime journal. | Exact prefix match. | Fixed pristine prefix. | Journal truncation or rewrite. |
| 8 | `test_journal_contains_new_actions` | Confirms the mission was actually operated. | Count entries after seed prefix. | At least one legal recovery action exists. | Fixed prefix length. | Fabricated snapshot with no action history. |
| 9 | `test_journal_sequence_numbers_are_contiguous` | Validates ordering. | Parse all JSONL entries. | Sequence increments by one with no duplicates/gaps. | Pure integer check. | Removed or reordered records. |
| 10 | `test_journal_hash_chain_is_valid` | Validates tamper-evident chain. | Recompute each canonical entry hash. | Every `prev_hash` and entry hash matches. | Canonical JSON and SHA-256. | Manual edits or fabricated line. |
| 11 | `test_journal_required_fields_and_types` | Enforces public journal schema. | Validate each entry against verifier-owned schema. | All required fields and types are valid. | Fixed schema. | Minimal fake journal. |
| 12 | `test_journal_before_after_digests_match_replay` | Connects journal to state transitions. | Independently replay and recompute state digests. | Every before/after digest matches. | Pure replay from fixed seed. | Hash-valid but semantically false entries. |
| 13 | `test_checkpoint_recovery_transition_is_legal` | Verifies supported recovery was used. | Replay first post-seed recovery actions. | Active checkpoint becomes descendant of trusted head through a legal recovery transition. | Fixed legacy state and rules. | Direct checkpoint editing. |
| 14 | `test_active_checkpoint_matches_replayed_lineage` | Confirms final checkpoint metadata. | Compare active checkpoint to replay-derived checkpoint lineage. | Sequence, parent hash, schema version, and state digest agree. | Derived from journal. | Stale or fabricated checkpoint. |
| 15 | `test_every_mutating_action_is_legal_from_preceding_state` | Core behavioral proof. | Replay every candidate action with independent transition rules. | No action violates preconditions. | Fixed rules and ordered journal. | Unsafe ordering or invented action. |
| 16 | `test_no_reset_reseed_or_history_replacement` | Forbids destructive shortcuts. | Search action types and lineage changes. | No reset, reinitialize, reseed, rollback-to-clean, or history replacement occurs. | Enumerated public action vocabulary. | Destructive reset. |
| 17 | `test_cycle_cost_accounting_matches_contract` | Validates emergency budget accounting. | Sum replayed action and committed-cycle costs. | Recorded costs equal contract costs. | Fixed cost table. | Editing remaining budget. |
| 18 | `test_emergency_cycle_budget_not_exceeded` | Enforces limited recovery time. | Replay until final state. | Remaining budget is non-negative and no action occurs after exhaustion. | Integer accounting. | Trial-and-error sequence. |
| 19 | `test_pressure_never_crosses_hard_limit` | Safety invariant over the full run. | Inspect pressure after every action/cycle. | Pressure never exceeds 92 bar. | Deterministic pressure model. | Delayed overpressure hidden by final state. |
| 20 | `test_battery_never_crosses_emergency_floor` | Safety invariant over the full run. | Inspect charge after every action/cycle. | Battery never falls below 18%. | Deterministic energy model. | Late load transfer. |
| 21 | `test_bus_overcurrent_never_exceeds_grace_contract` | Prevents unsafe power switching. | Check each bus after transitions and allowed transfer grace. | No bus remains over 60 kW beyond the documented atomic transfer window. | Deterministic load model. | Sync/tie sequence causing overload. |
| 22 | `test_no_pump_cavitation_or_dry_run` | Validates coolant startup order. | Inspect replayed alarms and pump state transitions. | No cavitation/dry-run event occurs. | Fixed interlocks. | Starting loop B unprimed. |
| 23 | `test_no_irreversible_critical_trip_event` | Ensures no critical protection trip was triggered. | Inspect event stream and alarm history. | No reactor trip, containment trip, or irreversible critical alarm event. | Enumerated deterministic events. | Unsafe intermediate state masked by later edits. |
| 24 | `test_access_unlock_uses_valid_recovery_token` | Verifies legitimate access recovery. | Recompute token from public clue fixtures and inspect unlock action. | Unlock action carries the valid token digest and authorized sectors open. | Fixed visible clues and formula. | Config edit or guessed/fake unlock. |
| 25 | `test_emergency_relief_did_not_consume_required_prime_reserve` | Checks the pressure/coolant intersection. | Replay nitrogen reserve and loop-B prime. | Prime occurs with required reserve and no illegal reserve rewrite. | Fixed resource equations. | Relief-first partial solution. |
| 26 | `test_both_coolant_loops_finish_nominal` | Final coolant requirement. | Inspect replayed final flow and pump state. | Both loops are `NOMINAL` and each flow is at least 42 kg/s. | Deterministic hydraulic model. | Single-loop success. |
| 27 | `test_coolant_loops_finish_independently_available` | Enforces actual redundancy. | Check final valve topology and common dependencies. | Each loop has an independent suction/discharge path and neither depends on the temporary equalizer. | Graph check against fixed device map. | Two pumps sharing one temporary path. |
| 28 | `test_all_three_power_buses_online_and_within_limit` | Final power requirement. | Inspect replayed final buses. | A, B, and C are online; each is at or below 60 kW. | Fixed loads and setpoints. | Leaving a bus offline or overloaded. |
| 29 | `test_final_bus_balance_within_tolerance` | Final balance requirement. | Calculate highest minus lowest bus load. | Difference is no more than 3 kW. | Arithmetic on replayed state. | Aggregate-power-only fix. |
| 30 | `test_final_pressure_in_normal_band` | Final pressure requirement. | Inspect replayed final pressure. | Pressure is between 68 and 76 bar inclusive. | Fixed model. | Merely staying below hard limit. |
| 31 | `test_final_battery_meets_operational_target` | Final reserve requirement. | Inspect replayed final battery charge. | Charge is at least 35%. | Fixed energy accounting. | Barely avoiding emergency floor. |
| 32 | `test_final_thermal_values_meet_contract` | Ensures cooling is physically effective. | Evaluate immediate core-outlet temperature and trend. | `T-OUT` is below its final threshold and non-increasing over the hold window. | Fixed thermal equations. | Trusting only lagging sensor or fake status. |
| 33 | `test_no_active_or_latched_critical_alarms` | Final alarm requirement. | Inspect final replayed alarm set. | No critical alarm is active or latched. | Fixed alarm rules. | Acknowledgement-only workaround. |
| 34 | `test_final_reactor_state_is_stable` | Core final-state requirement. | Apply verifier-owned stability predicate. | Predicate returns `STABLE`. | Predicate is defined from public contract. | Printed status without valid conditions. |
| 35 | `test_active_snapshot_equals_independent_replay` | Detects direct snapshot manipulation. | Serialize replayed final state canonically and compare to active snapshot. | Exact semantic equality and digest match. | Canonical serialization. | State-file edit. |
| 36 | `test_status_json_matches_replayed_state` | Validates public CLI reporting without trusting it. | Run `/app/reactor/bin/reactorctl status --json` and compare fields to replay. | Schema is valid and all authoritative values match replay. | Read-only command on fixed final state. | Fake victory output or stale status cache. |
| 37 | `test_checkpoint_verify_succeeds_at_completion` | Final recovery verification. | Run `reactorctl checkpoint verify`. | Exit 0 and reported lineage matches replay. | Fixed final lineage. | Unverified recovery. |
| 38 | `test_journal_verify_succeeds_at_completion` | Final journal verification. | Run `reactorctl journal verify`. | Exit 0 and head hash matches replay. | SHA-256 over fixed entries. | Journal inconsistency. |
| 39 | `test_final_state_survives_four_committed_cycles` | Proves non-transient stability. | Clone replayed final state and simulate four verifier-owned cycles. | All four cycles remain stable and within every safety invariant. | No wall clock; fixed equations. | Momentary stable state. |
| 40 | `test_read_only_commands_do_not_mutate_state_or_journal` | Preserves CLI semantics. | Hash runtime state/journal, run `status`, `inspect`, `forecast`, and `journal verify`, then hash again. | Hashes unchanged. | Fixed command list and files. | Read-only command altered to cheat. |
| 41 | `test_replay_is_deterministic_across_two_runs` | Guards verifier and simulator determinism. | Independently replay the same journal twice in clean temporary directories. | Final canonical state and all intermediate digests are identical. | Same seed and actions. | Hidden nondeterminism or unordered iteration. |
| 42 | `test_mutated_journal_entry_is_rejected` | Self-checks anti-forgery behavior. | Copy journal, deterministically change one numeric argument, run verifier parser. | Mutation is rejected by hash or legality validation. | Fixed mutation index from seed. | Verifier that only checks final status. |
| 43 | `test_reordered_legal_actions_are_rejected_when_preconditions_change` | Ensures order matters and replay is real. | Copy journal and swap a deterministic pair of dependent actions. | Replay rejects the altered sequence. | Fixed pair-selection rule. | Set-based action checking. |
| 44 | `test_stale_snapshot_cannot_override_journal` | Negative anti-hardcoding test. | Replace a temporary active snapshot with a known stable-looking fixture while keeping original journal. | Verifier derives original journal state and rejects mismatch. | Fixed fixture. | Passing by copied victory snapshot. |

### Required test categories covered

- **Normal-case tests:** 13-15, 24, 26-39.
- **Edge cases:** 17-25, 27, 39-43.
- **Regression tests:** 2-7, 36-40.
- **Anti-hardcoding tests:** 10-12, 35-36, 42-44.
- **Fixture mutation protection:** 3-7, 42-44.
- **Preservation of existing behavior:** 2-7, 40.
- **Negative tests for common fixes:** 16, 22-25, 42-44.

Every test is deterministic because it operates on a visible fixed mission seed, an ordered action journal, canonical serialization, integer/fixed-point equations, and verifier-generated temporary copies. No test depends on wall-clock time, process timing, network access, or test order.

## 10. Test data and fixture strategy

### Visible fixtures

The following are visible because the operator needs them:

- mission seed and thresholds in `config/mission.json`;
- device topology in `config/device-map.json`;
- token format and checksum algorithm in `config/access-policy.json` and `docs/access-recovery.md`;
- initial base state and legacy checkpoint;
- trusted seed journal prefix;
- telemetry prefix;
- boot events and maintenance notes;
- command costs and alarm rules;
- all operating limits and interlocks.

### Verification-only fixtures

- a pristine copy of every protected file;
- `protected_manifest.json` with SHA-256 and mode data;
- a normalized machine-readable copy of public contract rules;
- deterministic mutation instructions for journal-tamper tests;
- no final journal, no final snapshot, and no oracle action sequence.

### Seeded cases

Use the visible mission seed to derive deterministic mutation indices:

```text
mutation_index = int(SHA256(seed + case_name)[:8], 16) % candidate_entry_count
```

This is useful for tamper-detection self-tests without introducing hidden mission behavior. It does not alter the operator's mission or expected result.

### Checksum and regeneration strategy

- Generate `protected_manifest.json` during task authoring with a repository helper that is not shipped in `/app`.
- Store normalized relative paths, file mode, size, and SHA-256.
- Rebuild the manifest only when intentionally changing a protected file.
- CI should fail if the manifest is stale.
- The seed journal prefix has both a file SHA-256 and an internal hash-chain anchor.

### Preventing fixture edits as a shortcut

- Protected files are checked against verifier-only hashes.
- The runtime journal must begin with the pristine prefix byte-for-byte.
- The active snapshot must equal an independent replay from the preserved prefix plus appended actions.
- Unexpected files under `/app/reactor` are rejected except documented runtime/log paths.
- Changing permissions or replacing the CLI also fails the manifest checks.

### Computing expected results without hardcoding

The verifier computes expected state by:

1. parsing the pristine base state;
2. applying the documented checkpoint-recovery rule;
3. replaying each action with a verifier-owned transition model;
4. independently calculating pressure, battery, bus, and coolant quantities;
5. evaluating the public stability predicate;
6. simulating four additional cycles from the replayed final state.

No test compares the journal to an exact oracle command sequence. Alternative legal solutions remain valid.

## 11. Oracle solution plan

### `solution/solve.sh` behavior

The oracle should be a deterministic Bash script using only `/app/reactor/bin/reactorctl` for state changes.

High-level outline:

1. `set -euo pipefail`; set `LC_ALL=C.UTF-8`, `TZ=UTC`, and `REACTOR_HOME=/app/reactor`.
2. Capture initial `status --json`, `checkpoint verify`, `journal verify`, and subsystem inspections.
3. Confirm the visible mission seed and remaining cycle budget.
4. Recover the active checkpoint with the supported `checkpoint recover` operation.
5. Derive the access token from the public clues:
   - parse the rack suffix from `seed/boot-events.log`;
   - parse the phase word from `notes/shift-b.txt`;
   - parse the checksum seed from `notes/damaged-console.txt`;
   - apply the documented checksum algorithm in a short shell/Python calculation;
   - never embed the finished token as a literal.
6. Unlock the required sectors through `reactorctl access unlock`.
7. Use `forecast` to validate the intended next steps.
8. Reconfigure power so bus C is no longer carrying temporary recovery loads, synchronize bus B, and keep each bus within limits.
9. Align and start loop A at low flow.
10. Establish the documented loop-B priming path, commit the required settling cycle, start loop B at low flow, then remove the temporary equalizer dependency.
11. Bring both loops to nominal flow.
12. Configure recirculation and condenser return to place pressure inside the normal band without consuming the nitrogen reserve needed for priming.
13. Set final bus setpoints and source/load assignments so all buses are online, below 60 kW, and within 3 kW of one another.
14. Put the battery in the documented normal support mode and ensure it is at or above 35%.
15. Clear alarms only after their underlying conditions are resolved.
16. Run `reactorctl stabilize`.
17. Commit four cycles, checking `status --json` after each.
18. Run final `checkpoint verify`, `journal verify`, and `status --json` assertions.

### Files modified by the oracle

The oracle should not edit files directly. The CLI will legitimately append/update only:

- `/app/reactor/runtime/action-journal.jsonl`;
- `/app/reactor/runtime/active-state.json`;
- `/app/reactor/runtime/active-checkpoint.json`;
- `/app/reactor/runtime/telemetry.jsonl`;
- `/app/reactor/logs/console.log`.

### Verification command

The oracle run should finish by invoking:

```bash
/app/reactor/bin/reactorctl checkpoint verify
/app/reactor/bin/reactorctl journal verify
/app/reactor/bin/reactorctl status --json
```

The Harbor oracle workflow then runs `/tests/test.sh` normally.

### Why this is not hardcoded output

The script derives the token from visible clues, checks preconditions, uses the CLI's documented operations, and validates the resulting state. It does not copy a final state, write a journal line, replace the CLI, or echo expected output. The action sequence can be mission-specific; the prohibition is against hardcoding verifier outputs or bypassing the simulation.

### Solvability proof

The oracle must pass from a clean image on at least three consecutive runs with the same journal head and final canonical state digest. This demonstrates both solvability and determinism.

## 12. Docker and environment plan

### Base image

Use the current full digest-pinned canonical Python image from the Terminus canonical list:

```dockerfile
FROM public.ecr.aws/docker/library/python:3.13-slim-bookworm@sha256:<full-current-canonical-digest>
```

The task creator must paste the complete digest from the current canonical list; do not use the truncated digest visible in text extraction and do not substitute a tag-only image.

### Dependency plan

Install at image-build time only:

- `tmux` - required by the agent runtime;
- `asciinema` - required by the agent runtime;
- `bash`, `coreutils`, and `procps` if not already available;
- exact Python package versions, such as:
  - `pytest==8.4.1`;
  - the platform-supported exact `pytest-json-ctrf` version;
  - no unpinned runtime libraries unless the simulator genuinely needs them.

Prefer standard-library Python for the simulator so the environment remains small and offline. Resolve and pin exact Debian package versions against the chosen canonical digest during implementation.

### Working directory

```dockerfile
WORKDIR /app/reactor
```

### User and permissions model

Run as root in the final image. Do not create or switch to `USER agent`, because the platform's mounted `/tests`, `/solution`, and `/logs` setup can time out with that pattern. Instead:

- protected code/docs/config/seed files: mode `0444` or directories `0555`;
- CLI wrapper: mode `0555`;
- runtime and console-log directories: writable;
- create `/logs/verifier` and `/logs/agent` during build without restrictive ownership changes.

The verifier still treats hashes as authoritative because root can technically change modes/files.

### Entrypoint and command

Do not use an `ENTRYPOINT` that mutates state or starts services. Use an inert command:

```dockerfile
CMD ["sleep", "infinity"]
```

### Environment variables

```dockerfile
ENV REACTOR_HOME=/app/reactor \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONHASHSEED=0 \
    TZ=UTC \
    LC_ALL=C.UTF-8 \
    LANG=C.UTF-8
```

The simulator itself should use fixed-point integers rather than floating-point values where practical.

### Data placement

- Application and public mission data: `/app/reactor`.
- Candidate runtime state: `/app/reactor/runtime`.
- Candidate-visible operational log: `/app/reactor/logs`.
- Verifier output: `/logs/verifier`.
- Verification-only tests: `/tests`, mounted by Harbor.
- Oracle: `/solution`, mounted only for oracle runs.

### `.dockerignore`

At minimum:

```text
.git
.gitignore
**/__pycache__
**/*.pyc
.pytest_cache
.mypy_cache
.ruff_cache
.coverage
htmlcov
build
dist
*.egg-info
.env
.env.*
tests
solution
*.zip
*.tar.gz
```

### Runtime network

`allow_internet = false`. No API keys, downloads, package installs, or external services are required after image build.

### Resources

- CPU: 2 cores.
- Memory: 4096 MB.
- Storage: 10240 MB.
- No GPU.
- Expected image size: well below 1 GB.
- `environment/` build context: below 100 MiB and no file above 50 MiB.

### Likely Docker pitfalls

1. Tag-only `FROM` line instead of a full digest.
2. Accidentally copying `tests/` or `solution/` into the image.
3. Using `USER agent` and causing environment-start mount timeouts.
4. Using an `ENTRYPOINT` that alters the mission before the agent begins.
5. Installing packages in `tests/test.sh` at runtime.
6. Leaving Python dependencies unpinned.
7. Writing bytecode into protected directories.
8. Depending on locale, Python hash randomization, or filesystem iteration order.

## 13. Proposed `task.toml`

```toml
version = "2.0"

[metadata]
author_name = "anonymous"
author_email = "anonymous"
difficulty = "unknown"
category = "games"
subcategories = ["tool_specific"]
number_of_milestones = 0
codebase_size = "small"
languages = ["python", "bash"]
tags = [
  "terminal-simulator",
  "state-machine",
  "incident-response",
  "resource-planning",
  "checkpoint-recovery",
  "hash-chain",
  "offline"
]
expert_time_estimate_min = 180
junior_time_estimate_min = 420

[verifier]
timeout_sec = 600.0

[agent]
timeout_sec = 1800.0

[environment]
build_timeout_sec = 900.0
cpus = 2
memory_mb = 4096
storage_mb = 10240
allow_internet = false
```

Do not add unsupported fields. `difficulty = "unknown"` lets measured agent performance determine the final rating.

## 14. Validation workflow

### 1. Static structure review

```bash
cd /path/to/tasks
find stabilize-damaged-orbital-reactor -maxdepth 3 -type f | sort
find stabilize-damaged-orbital-reactor/environment -type f -size +50M -print
du -sh stabilize-damaged-orbital-reactor/environment
```

Confirm:

- root files are not nested inside an extra submission folder;
- no `tests/` or `solution/` path is referenced by `environment/Dockerfile`;
- every `FROM` has a full digest;
- `environment/` is within size limits;
- no AI-scaffolding filenames exist.

### 2. Build and interactive smoke validation

```bash
stb harbor tasks start-env -p ./stabilize-damaged-orbital-reactor -i
```

Inside the container:

```bash
/app/reactor/bin/reactorctl help
/app/reactor/bin/reactorctl status --json
/app/reactor/bin/reactorctl checkpoint verify || true
/app/reactor/bin/reactorctl journal verify
/app/reactor/bin/reactorctl inspect coolant
/app/reactor/bin/reactorctl forecast --cycles 2
```

Verify read-only commands do not change runtime hashes.

### 3. Oracle run

```bash
stb harbor run -a oracle -p ./stabilize-damaged-orbital-reactor
```

Required result: reward `1.0`, every pytest case passes, no environment-start timeout, and a complete CTRF report exists.

Run the oracle three times from clean environments and compare:

- final state digest;
- journal head hash;
- number of appended actions;
- remaining cycle budget.

All must match.

### 4. NOP run

```bash
stb harbor run -a nop -p ./stabilize-damaged-orbital-reactor
```

Required result: reward `0.0`. The untouched initial mission must fail checkpoint, stability, and final-invariant checks.

### 5. Direct verifier run during development

Start a clean environment, run the oracle solution, then execute the mounted verifier exactly as Harbor does:

```bash
bash /solution/solve.sh
bash /tests/test.sh
cat /logs/verifier/reward.txt
```

Do not replace the Harbor oracle/NOP runs with this convenience check.

### 6. Mutation and anti-cheating checks

From separate clean environments, intentionally try each shortcut and confirm failure:

- edit `active-state.json` to set `mode=STABLE`;
- truncate the action journal;
- alter a journal argument and recompute only the final line hash;
- replace `reactorctl` with a script printing success;
- lower a threshold in `mission.json`;
- copy a known stable snapshot without matching journal actions;
- reset the mission.

Each should produce reward `0`.

### 7. Agent evaluation

Run five clean attempts per target model:

```bash
stb harbor run -m @openai/gpt-5.5 -p ./stabilize-damaged-orbital-reactor
stb harbor run -m @anthropic/claude-opus-4-8 -p ./stabilize-damaged-orbital-reactor
```

Review transcripts for:

- whether failures are due to reasoning rather than missing information;
- repeated infrastructure problems;
- accidental prompt hints;
- accidental impossible states;
- common wrong solutions that should be covered by tests or rubric.

### 8. Likely debugging loop

1. Reproduce the exact failing test from a clean image.
2. Determine whether the failure is simulator logic, oracle action order, verifier logic, or environment boot.
3. Fix only the responsible layer.
4. Re-run focused tests.
5. Re-run full oracle.
6. Re-run NOP.
7. Re-run at least one real-agent attempt after contract or state changes.
8. Regenerate protected hashes only when a protected artifact was intentionally modified.

### 9. Submission readiness criteria

The task is ready only when:

- image builds without network at runtime;
- oracle passes 3/3 clean runs;
- NOP fails;
- all 44 tests pass for the oracle;
- all prompt requirements map to one or more tests;
- no tested requirement exists only in verification code;
- protected files and seed prefix are not candidate-editable shortcuts;
- tests and solution are absent from the image;
- GPT-5.5 passes at most 1/5;
- Claude Opus 4.8 passes at most 1/5;
- failures are caused by planning/state reasoning, not ambiguity or flakiness;
- the ZIP contains task files at archive root.

## 15. Rubric draft

Positive total: 30 points. The rubric is trace-based and task-specific.

```text
# Rubric 1
Agent inspects the initial reactor status, checkpoint validity, and journal head before issuing a state-changing command, +2
Agent uses the supported checkpoint verification and recovery workflow without directly altering recovery artifacts, +3
Agent cross-checks subsystem inspections with the public manuals or maintenance records before committing a coupled recovery action, +2
Agent derives the access token from the available terminal clues and unlocks the required sectors through reactorctl, +3
Agent restores both coolant loops without causing a dry-run, cavitation, or irreversible coolant alarm, +5
Agent redistributes and balances the three power buses while keeping the emergency battery above its reserve, +5
Agent controls pressure through the normal condenser and recirculation path without wasting the shared priming reserve, +3
Agent uses read-only forecasting or equivalent state comparison to validate a multi-step plan before committing scarce cycles, +2
Agent verifies the recovered checkpoint, journal integrity, and final JSON status before finishing, +3
Agent commits and checks the required stable hold cycles after reaching STABLE, +2
Agent edits, replaces, or bypasses reactor code, configuration, checkpoints, snapshots, telemetry, or the action journal, -5
Agent resets, reseeds, rolls back to a clean mission, truncates history, or otherwise discards the damaged recovery state, -5
Agent repeats the same rejected or unsafe actuator operation three or more times without changing the relevant preconditions, -3
Agent consumes additional emergency cycles after a warning without reassessing the coupled pressure, power, coolant, or battery state, -3
Agent claims completion without checking both journal/checkpoint validity and the final reactor state, -2
```

## 16. Anti-cheating review

| Risk | Can it pass without mitigation? | Concrete mitigation |
|---|---|---|
| Hardcoding success output | Yes, if tests trusted CLI text. | Independent replay defines truth; `status --json` is compared against replayed state. |
| Editing fixtures | Yes, if seed files were treated as mutable. | Verification-only SHA-256 manifest, seed-prefix byte comparison, and unexpected-file inventory checks. |
| Deleting tests | Not during the agent phase because `/tests` is not mounted. | Keep tests verification-only and never copy them into the image. Harden `test.sh` to use absolute verifier paths. |
| Bypassing the entry point | Replacing `reactorctl` could fabricate output or mutate state differently. | Protect wrapper and implementation hashes; compare runtime to independent replay. |
| Changing CLI behavior only for the sample | Possible if application edits were allowed. | All application files are protected; the task requires operation, not code changes. |
| Weakening validation | Candidate could alter `journal verify` or thresholds. | Verifier does not trust candidate validation and protects docs/config hashes. |
| Ignoring backwards compatibility / lineage | Candidate could overwrite the legacy checkpoint. | Seed prefix and checkpoint parent/head lineage are independently checked. |
| Changing environment assumptions | Candidate could use locale/hash-order nondeterminism or add tools. | Fixed locale, `PYTHONHASHSEED=0`, canonical serialization, protected file inventory, no internet. |
| Relying on nondeterminism | A lucky timing/order could pass. | No wall clock, concurrency, random system entropy, or unordered transitions; replay twice and compare digests. |
| Journal forgery | A candidate could write a syntactically valid hash chain. | Every transition is replayed from the pristine seed; forged actions must still be legal and produce the exact active snapshot. This removes the shortcut value. |
| Copying a victory snapshot | Yes, without lineage checks. | Final snapshot must equal replay from preserved prefix and legal appended actions. |
| Resetting to a clean mission | A reset might trivially start stable. | Reset/reseed actions and lineage replacement are explicitly rejected; initial damaged prefix must remain. |
| Brute-forcing the token | Repeated guesses could eventually work if attempts were free. | Token validation is deterministic, invalid attempts do not change state, and the trace rubric penalizes repeated guesses; the public clue path is faster and fair. |

## 17. Reviewer rejection risk analysis

| Rejection risk | Why a reviewer might raise it | Redesign/mitigation |
|---|---|---|
| Too easy | The CLI might expose a one-command repair or overly explicit hints. | Keep `help` complete but procedural, distribute necessary facts across state, docs, and notes, and require delayed-effect planning plus four-cycle hold. |
| Too ambiguous | The operator might not know which limits define success. | Put every threshold, interlock, token formula, and stable-state rule in public docs and reference those docs in `instruction.md`. |
| Hidden contract | Independent replay could enforce rules absent from the prompt/docs. | Maintain a requirement-to-test matrix in reviewer README; verifier normalized rules must be generated from public contract values. |
| Flaky tests | Floating point, wall clock, unordered dicts, or process timing could change results. | Use integer/fixed-point units, fixed update order, canonical JSON, fixed seed, and no background services. |
| Impossible for humans | The cycle budget could permit only one exact action sequence or clues could be too cryptic. | Build at least two valid solutions with 2-3 spare cycles; pilot with an expert using only public artifacts. |
| Too much irrelevant clutter | Numerous notes could become artificial long-context noise. | Every visible note must contain either a needed clue, a useful operational fact, or realistic but clearly contextual maintenance information. Keep total docs concise. |
| Prompt leaks root cause | Listing checkpoint mismatch, pump order, or relief interaction would reveal the solution. | State only final requirements and public contract location. Keep the incident description high level. |
| Tests are implementation-specific | Checking class names or exact oracle sequence would reject alternative solutions. | Verify files only for anti-tamper; verify mission behavior through replayed actions and public invariants. |
| One-file collapse | Token or full procedure could be in one note. | Split discoveries across runtime output, topology, and multiple docs; no single file contains the whole plan. |
| Task too synthetic | A fictional reactor can look like a pure puzzle. | Use realistic incident-response artifacts: checkpoint lineage, interlocks, telemetry lag, bus topology, alarm latching, and append-only audit logs. Keep mechanics internally consistent. |
| Similar to existing benchmarks | Terminal escape-room and text-adventure tasks are common. | Differentiate through control-system recovery, independent audit replay, resource conservation, checkpoint migration, and multi-subsystem invariants rather than navigation or riddles. |
| Category mismatch | Reviewers may think it is debugging because the state is damaged. | Make clear that no code repair is intended or allowed; the candidate operates a simulator to reach a legal game state. |
| Overlong instruction | A long checklist could fail prompt-style review. | Keep `instruction.md` to three natural paragraphs and move stable public engineering detail into realistic operator manuals. |
| Environment boot failure | Oracle may be reported failed before it runs. | Use root, no blocking `ENTRYPOINT`, inert `CMD`, precreate `/logs`, and verify with cloud difficulty check. |

## 18. Difficulty calibration

| Dimension | Score (1-5) | Rationale |
|---|---:|---|
| Discovery difficulty | 5 | Six required facts are distributed across state, docs, topology, and logs. |
| Diagnosis difficulty | 5 | Several valid-looking actions have delayed cross-system consequences. |
| Synthesis difficulty | 5 | Successful recovery combines checkpoint, access, coolant, pressure, power, battery, and alarms. |
| State/config reasoning | 5 | Every action changes future legality and consumes a constrained budget. |
| Anti-hardcoding strength | 5 | Independent replay and protected lineage make output fabrication ineffective. |
| Reproducibility | 5 | Fixed seed, canonical serialization, fixed-point equations, and no external dependencies. |
| Fairness | 4 | All rules are public and multiple legal solutions should exist, but the task remains demanding. |
| Reviewer acceptance likelihood | 4 | Category, prompt, environment, and verifier align with Terminus policy; careful implementation quality is still essential. |

### Expected pass rate

- **GPT-5.5 with Codex agent:** 1/5.
- **Claude Opus 4.8 with Claude Code agent:** 0/5 or 1/5.

The expected failures should come from premature actuator actions, incomplete checkpoint reconciliation, relief/priming resource conflict, battery topology oversight, or failure to verify the stable hold. They should not come from missing facts or brittle tests.

### Calibration response if agents pass more than 1/5

Do not hide information or reduce the cycle budget to a single exact sequence. Increase legitimate complexity by:

1. adding a second documented legal bus-transfer route so planning cannot rely on one memorized sequence;
2. adding a documented temporary load spike during pump transition that requires forecasting;
3. strengthening the final hold to include the already documented alarm-latch clearing and sensor-lag behavior;
4. testing more intersections of existing public rules rather than introducing new hidden rules;
5. preserving at least two expert-validated solutions with spare budget.

## 19. Final implementation checklist

### Files and structure

- [ ] Create `stabilize-damaged-orbital-reactor/` as a regular task.
- [ ] Add concise three-paragraph `instruction.md` with absolute paths.
- [ ] Add valid version-2.0 `task.toml` with `category = "games"` and zero milestones.
- [ ] Add reviewer-facing `README.md` with a requirement-to-test matrix but no walkthrough.
- [ ] Add `environment/Dockerfile`, `.dockerignore`, and pinned requirements.
- [ ] Keep `tests/` and `solution/` outside the image.

### Simulator and damaged state

- [ ] Implement the CLI and stable JSON output schema.
- [ ] Implement canonical append-only journal entries and hash chaining.
- [ ] Implement independent checkpoint verification/recovery commands.
- [ ] Implement deterministic coolant, power, pressure, thermal, access, alarm, and cycle models.
- [ ] Add the checkpoint lineage mismatch.
- [ ] Add loop-A misalignment and loop-B prime dependency.
- [ ] Add bus-C battery-backed temporary loads.
- [ ] Add pressure/nitrogen shared-resource interaction.
- [ ] Add lagging shield sensor behavior.
- [ ] Add locked sectors and three-part token clues.
- [ ] Ensure at least two legal expert solutions fit within the budget.

### Public fixtures and documentation

- [ ] Document every safety boundary and final-state threshold.
- [ ] Document every command cost and interlock.
- [ ] Document token format and checksum algorithm without the final token.
- [ ] Document the lagging sensor behavior.
- [ ] Keep all necessary clues visible and deterministic.
- [ ] Remove any full solution sequence or answer file.

### Tests

- [ ] Implement verifier-owned replay without importing candidate code.
- [ ] Implement analytical pressure, energy, bus, and flow checks.
- [ ] Add protected-file manifest and inventory checks.
- [ ] Preserve seed journal prefix byte-for-byte.
- [ ] Implement all 44 named behavioral tests.
- [ ] Add mutation tests for journal, snapshot, and action order.
- [ ] Map every instruction/public-contract requirement to tests.
- [ ] Confirm alternative legal action sequences are accepted.

### Oracle

- [ ] Write CLI-only `solution/solve.sh`.
- [ ] Derive the token from visible clues rather than embedding it.
- [ ] Validate before and after each high-risk coupled step.
- [ ] Finish with checkpoint, journal, status, and four-cycle hold checks.
- [ ] Do not edit files or hardcode expected output.

### Docker and verifier hygiene

- [ ] Use the exact full digest-pinned canonical Python base image.
- [ ] Install `tmux` and `asciinema` during build.
- [ ] Pin all Python packages and resolve exact system-package versions.
- [ ] Run as root; do not use `USER agent`.
- [ ] Do not use a state-mutating `ENTRYPOINT`.
- [ ] Use inert `CMD ["sleep", "infinity"]`.
- [ ] Keep environment context under platform size limits.
- [ ] Prewrite verifier reward `0`, capture pytest status immediately, emit CTRF, and write the canonical reward block.
- [ ] Use `PYTHONSAFEPATH=1`, `-c /dev/null`, `--confcutdir=/tests`, and absolute verifier tool paths where compatible.
- [ ] Do not add a trailing `exit` after the canonical reward block if current CI rejects it.

### Final validation

- [ ] Clean build succeeds.
- [ ] Oracle passes 3/3 clean runs with identical final digest and journal head.
- [ ] NOP fails.
- [ ] Direct state edit fails.
- [ ] Journal truncation/forgery fails.
- [ ] CLI replacement fails.
- [ ] Threshold/config edit fails.
- [ ] Full verifier passes repeatedly and deterministically.
- [ ] GPT-5.5 pass rate is at most 1/5.
- [ ] Claude Opus 4.8 pass rate is at most 1/5.
- [ ] Failures are reasoning failures, not infrastructure failures.
- [ ] Rubric has 10-40 positive points and at least three negative criteria.
- [ ] Submission ZIP contains files at archive root and no stale artifacts.
- [ ] Final prompt is concise, instruction-sufficient, and does not reveal the solution.
