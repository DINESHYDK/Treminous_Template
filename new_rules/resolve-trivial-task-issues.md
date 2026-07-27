# Resolving Trivial Task Issues in Project Terminus

This guide explains how to detect and fix Terminus tasks that are too easy or likely to be rejected because agents solve them trivially.

A task is considered trivial when it does not meaningfully test engineering reasoning, multi-step problem solving, environment interaction, or debugging skill.

## 1. What “Trivial” Means

A task is probably trivial if an agent can solve it by:

- Running one command
- Editing one obvious line
- Copying from visible tests
- Pattern-matching a common tutorial solution
- Reading the exact expected output
- Following hints already present in `instruction.md`
- Changing one config value with no discovery
- Implementing a very common function
- Hardcoding expected output
- Passing without inspecting multiple files
- Passing without running or understanding the project

In Terminus, trivial tasks are risky because tasks where the worst-performing frontier model scores above 80% are not accepted.

## 2. Common Signs a Task Is Too Easy

Use this checklist during review.

A task may be too easy if:

- [ ] The solution is one command.
- [ ] The solution is one small edit.
- [ ] The bug location is directly named in the prompt.
- [ ] The exact fix is described in the prompt.
- [ ] The task is a common tutorial exercise.
- [ ] The tests reveal the expected answer.
- [ ] The output can be hardcoded.
- [ ] The task has no edge cases.
- [ ] The task has no meaningful environment interaction.
- [ ] The task does not require running the code.
- [ ] The codebase has only one relevant file.
- [ ] Pattern matching is enough to solve it.
- [ ] The agent does not need to inspect logs, config, data, or failures.
- [ ] The task has no regression risk.
- [ ] The prompt contains hints, detection guidance, or step-by-step instructions.

## 3. Main Principle for Fixing Trivial Tasks

Do not make a task harder by making it vague, unfair, flaky, or confusing.

Make it harder by adding real engineering reasoning.

Good hardening adds:

- Discovery
- Debugging
- Edge cases
- Statefulness
- Multi-file interaction
- Regression preservation
- Tool/domain knowledge
- Deterministic verification

Bad hardening adds:

- Ambiguity
- Hidden requirements
- Randomness
- External network dependencies
- API keys
- Time-dependent behavior
- Hardware-dependent latency thresholds
- Contradictory requirements
- Huge irrelevant context

## 4. Remove Hints from `instruction.md`

The prompt should give the agent the **what**, not the **how**.

### Trivial version

```md
Fix the bug in `/app/parser.py` where empty lines are skipped incorrectly.
```

Problem:

- Names the exact file.
- Names the exact bug.
- Makes the task mostly a direct edit.

### Better version

```md
The import job in `/app` is dropping some records from the provided exports. Fix the pipeline so the generated report in `/output/report.json` includes all valid records and keeps the existing summary format.
```

Why this is better:

- The agent must inspect the project.
- The agent must reproduce or understand the failure.
- The agent must find the relevant parser or pipeline logic.
- The final output is clear and testable.
- The prompt does not reveal the solution.

## 5. Add Multi-Step Discovery

A task should require the agent to do several meaningful steps.

A stronger task often requires the agent to:

1. Inspect project files.
2. Run a failing command or test.
3. Read logs or generated output.
4. Identify the relevant source files.
5. Understand the root cause.
6. Modify code/config.
7. Re-run verification.
8. Check regressions or edge cases.

### Weak task

```md
Change the port from 8080 to 3000 in `/app/config.txt`.
```

### Stronger task

```md
The local service in `/app` starts but the health check cannot reach it under the provided runtime config. Fix the service configuration so the health check passes without changing the public CLI.
```

Why this is stronger:

- The agent must inspect config and startup behavior.
- The target behavior is clear.
- The exact fix is not revealed.

## 6. Add Meaningful Edge Cases

A task with only a happy path is often trivial.

Add edge cases that are realistic for the domain.

### Data-processing examples

Add cases like:

- Quoted commas
- Multiline fields
- Empty optional fields
- Unicode
- Duplicate IDs
- Different date formats
- Missing values
- Deterministic ordering
- Schema drift

Weak:

```md
Parse `/data/input.csv` and output JSON.
```

Better:

```md
The converter in `/app` works for the sample export but breaks on the provided real export with quoted delimiters, blank optional fields, and duplicate customer IDs. Fix it so `/output/customers.json` is deterministic and keeps the newest record per customer.
```

### API examples

Add cases like:

- Invalid input
- Missing fields
- Pagination with filters
- Error schema consistency
- Sorting stability
- Repeated requests
- Empty result sets

### Build examples

Add cases like:

- Clean environment build
- Lockfile mismatch
- Runtime artifact check
- Multi-stage Docker copy issue
- Feature flag propagation

### Scientific-computing examples

Add cases like:

- Non-uniform grids
- Boundary conditions
- Restart/checkpoint
- Floating-point tolerance
- Conservation invariants

## 7. Add Multiple Interacting Bugs

A single obvious bug is often solved too quickly.

A stronger task can include two or three related issues where fixing only one is insufficient.

Example hidden issue set:

```text
A report generator produces wrong totals because:
1. Refund rows are double-counted.
2. Timezone conversion shifts some records to the wrong day.
3. Output ordering is nondeterministic.
```

Prompt version:

```md
The report generator in `/app/reports` gives inconsistent daily totals for the provided store exports. Fix it so `/output/daily_summary.json` is stable across runs and matches the intended accounting rules for sales and refunds.
```

Why this works:

- The prompt stays concise.
- The agent must investigate.
- Tests can verify all three issues.
- The task becomes reasoning-heavy without becoming vague.

## 8. Add Stateful Behavior

Stateful workflows are usually harder than one-shot scripts.

Good stateful patterns:

- Restart from checkpoint
- Resume after crash
- Database migration from legacy state
- Cache invalidation
- Incremental rebuild
- Save/load workflow
- Idempotent repeated runs
- Partial failure recovery

Example:

```md
The ingestion job in `/app/ingest` works from a clean run but skips records when resumed from the included checkpoint. Fix resume behavior so repeated interrupted runs produce the same output as a fresh run.
```

Why this is stronger:

- Requires understanding previous state.
- Requires comparing clean and resumed workflows.
- Prevents shallow one-path fixes.
- Tests can verify idempotency and equivalence.

## 9. Require Preserving Existing Behavior

Agents often fix one case and break another. Add regression requirements.

Prompt pattern:

```md
Fix the legacy import bug without changing the current v2 export behavior.
```

Tests should verify:

- The broken legacy case is fixed.
- The existing modern case still works.
- Output schema remains stable.
- Existing CLI/API behavior is preserved.
- Edge cases still pass.

This prevents shallow or destructive solutions.

## 10. Increase Relevant Codebase Context

If the task has only one relevant file, agents may solve it by direct pattern matching.

Add relevant project structure, such as:

```text
/app/
├── cli.py
├── config.yaml
├── ingest/
│   ├── parser.py
│   ├── normalize.py
│   └── checkpoint.py
├── data/
│   ├── clean.csv
│   └── legacy.csv
└── README.md
```

Good added context:

- Config files
- CLI wrappers
- Data fixtures
- Logs
- Multiple modules
- Legacy and current formats
- Output schema files
- Service startup scripts

Bad added context:

- Random irrelevant files
- Huge unrelated documents
- Duplicate noise files
- Misleading requirements not used by tests
- Files added only to inflate size

The extra context should be meaningful.

## 11. Strengthen Tests Against Hardcoding

If the test checks only a final constant, agents may hardcode it.

### Weak test

```python
def test_processed_data():
    data = json.load(open("/data/output.json"))
    assert data["total"] == 42
```

### Better test

```python
def test_computation():
    """Verify that output total is computed from the input values."""
    input_data = json.load(open("/data/input.json"))
    output_data = json.load(open("/data/output.json"))
    expected = sum(item["value"] for item in input_data)
    assert output_data["total"] == expected
```

Better tests:

- Compute expected values from inputs.
- Use multiple fixtures.
- Check properties and invariants.
- Check schema.
- Check deterministic ordering.
- Check behavior across multiple inputs.
- Verify existing behavior is preserved.
- Verify outputs are derived, not static.

## 12. Prevent Editable Data Shortcuts

If agents can edit input data or expected files to pass, the task becomes trivial or invalid.

Avoid:

- Expected outputs stored in writable agent paths.
- Tests that trust files the agent can modify.
- Tests that compare output to a visible answer file.
- Ground truth generated from mutable files.

Prefer:

- Ground truth embedded in verifier logic.
- Ground truth computed from immutable fixtures.
- Hidden verifier-only assets.
- Tests that validate computation from input.
- Tests that verify multiple independent properties.

Bad:

```python
expected = json.load(open("/app/expected.json"))
actual = json.load(open("/output/result.json"))
assert actual == expected
```

If `/app/expected.json` is visible and writable, the agent may edit it.

Better:

```python
source = json.load(open("/data/input.json"))
actual = json.load(open("/output/result.json"))

expected_total = sum(row["amount"] for row in source if row["status"] == "paid")
assert actual["paid_total"] == expected_total
```

## 13. Convert Implementation Tasks into Debugging Tasks

Implementation tasks are often easier than debugging tasks.

### Trivial implementation task

```md
Implement pagination for `/api/items`.
```

### Stronger debugging task

```md
The local API in `/app/server` returns correct results for the first page but drops some records on later pages when filters are active. Fix pagination so filtered results are complete and stable.
```

Why debugging is stronger:

- Requires reproduction.
- Requires understanding existing behavior.
- Requires finding the relevant code.
- Requires preserving working behavior.
- Reduces direct tutorial matching.

## 14. Add Niche Tool or Domain Knowledge

Use specialized but fair knowledge to make tasks harder.

Good examples:

- FFmpeg stream mapping
- Graphviz escaping
- SQLite migration behavior
- CMake target linking
- Docker multi-stage artifact copying
- Pandas dtype inference
- Timezone/date boundary handling
- Numerical solver stability
- Auth normalization
- SQL join cardinality
- Checkpoint/restart consistency
- Shell pipeline error handling

Rules:

- The task must remain self-contained.
- Do not require live internet.
- Include enough local context for an expert to solve.
- Tests should verify behavior, not exact implementation.

## 15. Add Deterministic Regression Tests

Regression tests make shallow fixes fail.

Include tests for:

- Existing supported inputs
- New edge-case inputs
- Empty or boundary cases
- Repeated runs
- Fresh and legacy states
- Clean and resumed workflows
- Valid and invalid API requests
- Multiple output formats if relevant

Example regression idea:

```text
The task fix must pass both:
1. `/data/legacy_export.csv`
2. `/data/current_export.csv`
```

This prevents agents from only fixing the failing fixture.

## 16. Add Idempotency Requirements

A task becomes stronger when re-running it must be safe.

Useful for:

- Migrations
- Data pipelines
- Build scripts
- Config generators
- File sync tools
- Checkpoint workflows
- System setup scripts

Prompt pattern:

```md
Fix the setup script in `/app/scripts` so it can be run repeatedly without duplicating config entries or deleting existing valid data.
```

Tests can run the command twice and compare final state.

## 17. Use Invariants Instead of Exact Outputs

Invariant-based tests are harder to game and often more robust.

Examples:

### Data task invariants

- Total rows preserved
- IDs unique
- Output sorted deterministically
- Totals match input-derived sums
- No invalid records included
- Required fields present

### Scientific task invariants

- Mass/energy conserved within tolerance
- Output remains finite
- Boundary values remain fixed
- Restarted run matches clean run
- Error decreases monotonically

### API task invariants

- Pagination covers all filtered results exactly once
- Invalid requests return correct status and schema
- Sorting is stable
- Auth-protected paths remain protected

### Build task invariants

- Binary reports correct version
- Runtime image contains expected artifact
- Lockfile and manifest are consistent
- Clean build succeeds without network runtime fetches

## 18. Make the Agent Verify the Fix

Tasks become stronger when successful completion naturally requires verification.

Good verification targets:

- Run test suite
- Run CLI on multiple fixtures
- Start local service and call health endpoint
- Compare fresh vs resumed output
- Inspect generated artifact
- Query database state
- Render tool output
- Validate schema

Do not write the instruction as step-by-step commands, but design the task so verification is necessary.

## 19. Improve Prompt Without Adding Hints

When repairing a trivial prompt, clarify the goal but hide the path.

### Too hinty

```md
The bug is in `/app/cache.py`; the key is missing the user ID. Add user ID to the cache key.
```

### Better

```md
The service in `/app` sometimes returns another user's cached profile data after switching accounts. Fix the caching behavior so profile responses stay isolated per user without breaking the existing cache tests.
```

This gives:

- Clear problem
- Clear success condition
- No exact fix
- Realistic debugging context

## 20. Trivial-to-Strong Examples

### Example 1: Config task

Trivial:

```md
Change `DEBUG=true` to `DEBUG=false` in `/app/config.env`.
```

Stronger:

```md
The app in `/app` starts in development mode even when launched with the production config. Fix the config loading path so production mode is used for the provided runtime environment without breaking local defaults.
```

Added difficulty:

- Config precedence
- Environment behavior
- Regression preservation

### Example 2: Parser task

Trivial:

```md
Fix `/app/parser.py` so it handles empty lines.
```

Stronger:

```md
The importer in `/app` drops valid records from the provided vendor export. Fix the parsing flow so blank optional fields are preserved, invalid rows are skipped with a reason, and `/output/import_summary.json` is deterministic.
```

Added difficulty:

- Discovery
- Multiple edge cases
- Deterministic artifact
- Validation logic

### Example 3: Build task

Trivial:

```md
Install the missing package so the build passes.
```

Stronger:

```md
The project in `/app` builds on the original developer machine but fails in a clean container because the dependency metadata and lockfile disagree. Fix the build configuration so a clean install and test run succeed reproducibly.
```

Added difficulty:

- Lockfile reasoning
- Clean environment behavior
- Reproducibility

### Example 4: API task

Trivial:

```md
Add a `/health` endpoint.
```

Stronger:

```md
The local API in `/app/server` reports healthy before its backing store is ready. Fix the health behavior so readiness reflects the database state while the existing liveness endpoint remains fast and unchanged.
```

Added difficulty:

- API semantics
- State dependency
- Preserving existing behavior

### Example 5: Data output task

Trivial:

```md
Write the total to `/output/total.txt`.
```

Stronger:

```md
The summarizer in `/app` produces inconsistent totals when the same transaction appears in both daily and monthly exports. Fix the reconciliation logic so `/output/summary.json` counts each transaction once and remains stable across repeated runs.
```

Added difficulty:

- Deduplication
- Multiple inputs
- Idempotency
- Deterministic output

## 21. What Not to Do

Do not make a task harder by adding:

- Ambiguous instructions
- Hidden requirements
- Unstated test behavior
- Randomness without seeds
- Flaky tests
- Network calls
- API keys
- Latency thresholds
- Exact oracle-performance thresholds
- Huge irrelevant files
- Contradictory requirements
- Requirements that only one implementation can satisfy
- A prompt with 30 bullets
- Tests that check style instead of behavior
- Tests that depend on execution order

Harder should mean deeper engineering reasoning, not more confusion.

## 22. Trivial Task Repair Workflow

When a task is too easy, follow this process.

### Step 1: Identify why it is trivial

Ask:

- Is the bug location obvious?
- Is the fix stated in the prompt?
- Can the expected output be hardcoded?
- Are tests too shallow?
- Is there only one relevant file?
- Are there no edge cases?
- Does the task require no verification?
- Is it a common tutorial problem?

### Step 2: Remove answer leakage

Check:

- `instruction.md`
- visible tests
- Dockerfile
- data files
- README
- comments
- Git history
- expected output files

Remove or hide anything that directly reveals the answer.

### Step 3: Add meaningful complexity

Choose one or more:

- Edge cases
- Multi-file discovery
- Stateful workflow
- Regression behavior
- Multiple interacting bugs
- Tool-specific behavior
- Domain-specific rule
- Fresh vs legacy state
- Clean vs resumed run

### Step 4: Strengthen tests

Add tests that:

- Compute expected values from inputs.
- Verify schema and invariants.
- Cover edge cases.
- Check repeated runs.
- Check preserved behavior.
- Prevent data editing shortcuts.

### Step 5: Re-run validation

Run:

```bash
harbor run -a oracle -p <task-folder>
```

The oracle must pass.

Then run real agents when possible:

```bash
# GPT-5.5 (EC CLI)
stb harbor run -m @openai/gpt-5.5 -p <task-folder>

# Claude Opus 4.8
stb harbor run -m @anthropic/claude-opus-4-8 -p <task-folder>
```

Analyze whether failures are good failures.

## 23. Final Repair Checklist

Use this before resubmitting a repaired trivial task.

- [ ] Prompt no longer reveals the exact file/line/fix unless necessary.
- [ ] Prompt gives the what, not the how.
- [ ] Task requires at least 5 meaningful terminal-command steps.
- [ ] Agent must inspect multiple files, data, logs, or configs.
- [ ] Task includes realistic edge cases.
- [ ] Tests cover regressions.
- [ ] Tests compute expected values or verify invariants.
- [ ] Expected outputs cannot be hardcoded easily.
- [ ] Data files cannot be edited to fake success.
- [ ] Task has deterministic verification.
- [ ] Oracle solution still passes.
- [ ] NOP agent still fails.
- [ ] No runtime network dependency was added.
- [ ] No latency-based or flaky checks were added.
- [ ] Task is harder because of reasoning, not ambiguity.
- [ ] The repaired task remains realistic and interesting.

## 24. Best Rule

If a task is trivial, do not just add more words.

Add a more realistic failure mode.
