version: 2

# stabilize-damaged-orbital-reactor

## Authoring Brief

### Metadata

- task_name: stabilize-damaged-orbital-reactor
- category: games
- subcategories: tool_specific
- difficulty: hard
- codebase_size: small
- languages: python, bash
- author_name: DINESHYDK
- author_email: dineshkrishnayeturi@gmail.com
- expert_time_estimate_min: 180
- junior_time_estimate_min: 420
- source_plan: task-implementations/stabilize-damaged-orbital-reactor-plan.md

### Triviality (Avoidance) Ledger

- Not a one-command repair; requires checkpoint lineage recovery, access token derivation, coolant priming order, bus load transfer, and pressure management without exhausting nitrogen reserve.
- Not source-code patching; candidate operates `/app/reactor/bin/reactorctl` only.
- Not a boolean answer-key task; verifier independently replays journal and derives final state.
- Not grep-only; token inputs split across boot log, shift notes, and console transcript.
- Not a reset shortcut; seed journal prefix must remain byte-for-byte intact.
- At least two legal expert solutions must fit within emergency cycle budget with spare cycles.

### Per-gate Pitfall Inventory

- RC2: avoid naming internal module paths in instruction; use `/app/reactor/bin/reactorctl` and `/app/reactor/docs` only.
- CR1/CR8: no fix-path symbol leaks in instruction; operational actions not patch symbols.
- GX6: symptom-to-action causation via public docs, not patch verbs.
- GX9: observation-rich status JSON and journal replay, not scenario→boolean tables.
- Collapse: independent verifier replay prevents hardcoded `STABLE` or snapshot copy.
- Dockerfile: canonical digest-pinned Python base, tmux/asciinema, pytest in image not test.sh.
- NOP must fail on untouched damaged seed state.

### Initial Draft Commitments

- Three-paragraph natural `instruction.md` per plan section 3.
- `output_contract.toml` at task root with status JSON schema and user-visible CLI paths.
- Simulator under `environment/app/reactor/` with ~35-45 files.
- Verifier-owned `independent_replay.py` and `analytical_checks.py`; no imports from candidate code.
- 44 behavioral tests in `test_outputs.py` plus supporting modules.
- Oracle `solve.sh` uses CLI only; token derived from visible clues, not literal embed.
- `README.md` reviewer matrix local-only, excluded from submission zip.
- Reference pattern: `justification_if_none` (no promoted games/simulator reference).

### category_profile

- bug_family: operational_recovery_state_machine
- profile_name: state_recovery_crash_consistency
- allowed_instruction_disclosures: recovery command interface, final stability requirements, safety bands from public docs, checkpoint/journal verify commands, no-edit/no-reset restrictions, access recovery via public procedure.
- forbidden_instruction_leaks: token value, actuator sequence, checkpoint discrepancy location, sensor misinterpretation recipe, valve/bus assignment, relief-before-prime trap.
- category_specific_hardness_bar: public recovery contract complete; broken lineage and coupled subsystems discovered through operation and docs.
- category_specific_verifier_risks: nondeterministic replay, trusting CLI text over replay, hidden snapshot golden files.
- coverage_role: games/tool_specific terminal simulator with checkpoint/journal recovery semantics.

### realism_source

- source_type: synthetic_exception
- evidence_basis: fictional orbital reactor control room modeled on real incident-response patterns (checkpoint lineage, interlocks, audit journal, bus topology, lagging sensors).
- upstream_or_synthetic_rationale: no single upstream bug; synthetic but internally consistent control-system recovery scenario.
- minimization_preserves: append-only journal, interlock graph, resource conservation, and multi-subsystem coupling.
- synthetic_exception_review: documented in plan section 17; differentiated from text-adventure by independent replay and engineering invariants.

### reference_pattern

- justification_if_none: Operational terminal simulator with independent journal replay and games/tool_specific category; no promoted reference in docs/reference_tasks/index.json matches this authoring pattern.

### actionability_plan

- verifier_command_visible: yes — instruction names `reactorctl checkpoint verify`, `journal verify`, `status --json`.
- source_fix_intent_visible: no source fix — instruction states do not edit code/config/state files.
- generated_output_rule_visible: yes — state changes only through `reactorctl`; static writes insufficient.
- exact_formula_home: public docs (`operator-contract.md`, `access-recovery.md`, subsystem manuals).
- schema_home: `status --json` schema disclosed in instruction and operator-contract; output_contract.toml for authoring.

### waiver_plan

- waivers_expected: none initially
- waiver_rationale: design targets PASS on collapse without waivers; revisit only if realistic RC2 path pressure on public artifact names.

### satisfiability_risk

- rc2_planned_name_risk: low — public paths are product interface (`reactorctl`, docs topics).
- gx9_contract_risk: low — observation records and replay-derived checks, not boolean answer keys.
- cr1_symbol_frontier_risk: low — no code patch frontier; operational command vocabulary only.
- hidden_contract_risk: medium — mitigate via requirement-to-test matrix and public doc parity.

### platform_files

- path: task.toml
  role: task metadata and timeouts
- path: instruction.md
  role: public operator prompt
- path: output_contract.toml
  role: repo-local contract authoring metadata
- path: construction_manifest.json
  role: symbol table and forbidden-token registry for Step 2b
- path: environment/Dockerfile
  role: offline simulator image build
- path: solution/solve.sh
  role: deterministic oracle via CLI only
- path: tests/test.sh
  role: verifier launcher and reward writer
- path: tests/test_outputs.py
  role: behavioral pytest suite

### task_files

- path: environment/app/
  role: complete terminal simulator tree (CLI, config, docs, seed, runtime)
- path: tests/independent_replay.py
  role: verifier-owned state replay engine
- path: tests/analytical_checks.py
  role: independent conservation and boundary checks
- path: tests/protected_manifest.json
  role: SHA-256 integrity manifest for protected files
- path: tests/fixtures/
  role: pristine seed copies and mutation cases

### fix_frontier

- count: 0 code-fix symbols (operational recovery, not source repair)
- distribution: N/A — solver discovers legal command sequence across checkpoint, access, coolant, power, pressure subsystems
- naming_policy: public CLI verbs and doc topic names only in instruction
- forbidden_stems: patch, fix, bug, oracle, solve
- helpers_policy: forecast and inspect are read-only public commands
- symbol_thin_preferred: yes — no implementation symbol frontier

### contract_surface

- boolean_fields_max: 0 named verdict booleans in output artifacts
- direct_boolean_assertions_max: minimal — derive from replayed state not hardcoded flags
- preferred_assertion_styles: replay legality, conservation checks, digest equality, hold-cycle stability
- forbidden_assertion_styles: exact oracle command sequence match, boolean answer-key fields

## Instruction draft

The orbital reactor at `/app/reactor` came back from an incomplete recovery and is still in emergency mode. Use `/app/reactor/bin/reactorctl` to stabilize it before the remaining emergency-cycle budget is exhausted. The operator contract and recovery notes under `/app/reactor/docs` describe the command semantics, safety bands, interlocks, access-recovery procedure, and what qualifies as redundant coolant and balanced power.

Finish with the recovered checkpoint active, both coolant loops operating normally, all three power buses online and balanced, vessel pressure in its normal band, the battery above its operational reserve, no critical alarm active or latched, and the reactor reporting `STABLE`. Unlock the protected sectors using the token derived from the terminal clues, and keep the reactor stable for at least four committed cycles after stabilization.

All state-changing work must go through `/app/reactor/bin/reactorctl`. Do not edit or replace application code, configuration, checkpoints, snapshots, telemetry, or journal files; do not reset the mission or truncate/rewrite its history. Before you finish, `/app/reactor/bin/reactorctl checkpoint verify`, `/app/reactor/bin/reactorctl journal verify`, and `/app/reactor/bin/reactorctl status --json` must all succeed and agree with the final state.

## Public contract summary

Thresholds live in `/app/reactor/docs/operator-contract.md`: pressure normal band 68–76 bar, hard limit 92 bar, battery emergency floor 18%, operational target ≥35%, bus limit 60 kW each, bus imbalance ≤3 kW, coolant minimum 42 kg/s per loop, stable hold four committed cycles.

## Implementation sequence

1. Dockerfile + pinned deps + WORKDIR `/app/reactor`, CMD sleep infinity, protected file permissions.
2. Core simulator: state, journal, checkpoints, transitions, canonical JSON hashing.
3. Subsystems: coolant, power, pressure, thermal, alarms, access, simulator cycle engine.
4. Seed damaged state + public docs/notes/clues.
5. Oracle solve.sh (CLI-only, clue-derived token).
6. Verifier replay + 44 tests + protected manifest.
7. Gate loop: task_gate → check-task → harbor oracle/NOP.
