# Project Terminus Task Idea Generation Guide

This guide helps generate strong Terminus task ideas that are realistic, novel, multi-step, testable, and likely to challenge frontier AI coding agents.

## Core Idea Standard

A strong task idea should satisfy this sentence:

> An expert human engineer can solve it confidently in a bounded amount of time, but frontier AI coding agents may fail because the task requires real discovery, reasoning, debugging, and verification.

Good task ideas are realistic engineering situations with enough structure to be testable.

## What Makes a Good Task Idea

A good idea usually includes:

- A realistic broken or incomplete system
- Several files or components to inspect
- A clear final state
- Deterministic verification
- No live external dependencies
- No hidden impossible information
- A meaningful source of agent failure
- A reason the task is useful or interesting

Strong tasks often require:

- Multi-step command chaining
- Reading logs or failing tests
- Understanding existing code
- Fixing root causes, not symptoms
- Handling edge cases
- Managing environment/configuration state
- Producing a verifiable artifact

## Avoid Bad Idea Shapes

| Bad idea type | Why it fails |
|---|---|
| One-liner | Solved instantly |
| Trivia | Tests memorization, not engineering |
| Pure algorithm toy | Often overrepresented and easy |
| Vague improvement | Not verifiable |
| Live API task | Requires network/API keys |
| Time-dependent task | Non-reproducible |
| Latency-only task | Hardware-dependent |
| Impossible task | Unfair |
| Huge instruction-following task | Tests prompt compliance, not engineering |
| Existing benchmark variant | Not novel |

Bad examples:

```md
Write a function that reverses a string.
```

```md
Build a web scraper.
```

```md
Make this app better.
```

```md
Query the Twitter API for trending topics.
```

## Strong Task Idea Formula

Use this template:

```text
A [system/tool/codebase] currently fails when [specific realistic condition].
The agent must inspect [files/logs/configs/data], identify [root cause or missing behavior],
modify [components], and verify [deterministic final state].
```

Example:

```text
A Python CSV ingestion pipeline works for the sample file but corrupts records when quoted delimiters and multiline fields appear together. The agent must inspect the parser, config, and failed output, fix the parsing path, and verify the normalized JSON output is stable for multiple edge-case files.
```

## Difficulty-Oriented Idea Design

### Easy idea shape

- 3–5 steps
- One main component
- One or two tricky aspects
- Clear output
- Standard tools

Example:

```text
A CLI tool fails to include hidden files when generating a directory manifest. Fix the scan logic and write the manifest to `/output/manifest.json` with deterministic ordering.
```

### Medium idea shape

- 5–10 steps
- Multiple files
- Some configuration or edge cases
- Familiar technology combined with non-obvious behavior

Example:

```text
A Node/Express API passes unit tests but fails integration tests because pagination, filtering, and error responses are inconsistent across two endpoints. Fix the handlers and shared validation so the mocked API behaves consistently.
```

### Hard idea shape

- 10+ steps
- Multi-file or multi-service discovery
- Subtle root cause
- Niche tool/domain behavior
- Stateful workflow
- Non-obvious edge cases
- Requires verification beyond one test run

Example:

```text
A finite-volume heat diffusion solver works on square uniform grids but becomes unstable on rectangular grids, non-uniform spacing, and restart-from-checkpoint runs. Fix the numerical update, boundary handling, and checkpoint restore path so reference invariants hold.
```

## Category Idea Patterns

## `system-administration`

Use for OS-level configuration, services, users, permissions, networking, and environment setup.

Strong patterns:

- Broken systemd service with environment/path/permission interaction.
- Nginx config that works locally but fails under reverse proxy headers.
- User/group permissions causing a daemon to start but fail at runtime.
- Log rotation or cron workflow silently dropping files.
- Service startup order issue involving sockets or generated config.

Example ideas:

1. A service starts under root but fails under the intended app user because generated config and log directories have mismatched ownership.
2. A local Nginx reverse proxy serves static assets but breaks API routing because trailing slashes and upstream paths are mishandled.
3. A backup script works manually but fails from cron because environment variables, relative paths, and permissions differ.
4. A process supervisor restarts a worker repeatedly because health checks observe the wrong port and stale PID file.
5. A package install script leaves a CLI unavailable to non-root users because PATH and symlinks are configured incorrectly.

Hardening knobs:

- Add logs in multiple locations.
- Include misleading symptoms.
- Require permissions plus config fixes.
- Require idempotent behavior.
- Test with a non-root user.

## `build-and-dependency-management`

Use for compilation, dependency conflicts, package managers, lockfiles, Docker builds, and build systems.

Strong patterns:

- Build passes locally but fails in clean Docker environment.
- Lockfile and manifest disagree.
- Multi-stage Docker build omits runtime artifact.
- CMake/Make target builds wrong source file.
- Transitive dependency version changes break tests.

Example ideas:

1. A C++ project builds on the host but fails in Docker because CMake links headers from one target and objects from another.
2. A Python package has a stale lockfile that installs incompatible transitive dependencies for Python 3.11.
3. A Node project uses `npm install` locally but CI requires reproducible `npm ci`; fix package metadata and lockfile.
4. A multi-stage Docker build compiles a binary but copies the wrong artifact into the runtime stage.
5. A Rust workspace builds one crate but tests fail because feature flags are not propagated to an internal dependency.

Hardening knobs:

- Include multiple package managers.
- Require lockfile repair.
- Add build cache traps.
- Use multi-stage Docker.
- Include tests that verify runtime artifact, not only build success.

## `data-processing`

Use for parsing, transforming, filtering, aggregating, and deriving outputs from files or datasets.

Strong patterns:

- Parser handles happy path but fails quoted/newline/unicode cases.
- Aggregation double-counts records across partitions.
- Schema drift between input versions.
- Sorting or deduplication must be deterministic.
- Checkpointed pipeline resumes incorrectly.

Example ideas:

1. A log aggregator misses multiline stack traces and incorrectly attributes errors to the next request.
2. A JSONL-to-Parquet converter drops records when optional fields are missing or out of order.
3. A CSV reconciliation job double-counts refunds when records appear in both daily and monthly exports.
4. A directory manifest generator is nondeterministic because file order and symlink handling vary.
5. A data-cleaning script treats empty strings, nulls, and zeros as the same value and corrupts totals.

Hardening knobs:

- Add multiple input files.
- Include malformed but valid edge cases.
- Require deterministic output ordering.
- Add schema validation.
- Test properties, not static answer files.

## `games`

Use for terminal games, puzzles, interactive simulations, or game-like environments.

Strong patterns:

- Agent must infer rules from game state.
- Terminal puzzle requires interacting with files or commands.
- Simulation engine has a rules bug.
- Save/load state is inconsistent.
- Scoring logic has a subtle edge case.

Example ideas:

1. A terminal dungeon generator produces unreachable exits because room connectivity is checked before locked doors are placed.
2. A card-game simulator mis-scores hands when wildcards and tie-breakers interact.
3. A Sokoban-like puzzle verifier accepts invalid solutions when boxes pass through walls after undo.
4. A text adventure save file loses inventory flags after restoring from checkpoints.
5. A turn-based combat simulator applies status effects in the wrong order when multiple effects expire.

Hardening knobs:

- Add hidden edge-case boards.
- Require save/load correctness.
- Include deterministic seeds.
- Test invariants across simulations.
- Avoid purely puzzle-answer hardcoding.

## `software-engineering`

Use for feature development, bug fixing, algorithms, tests, refactoring, optimization, and maintenance.

Strong patterns:

- Existing feature works for simple cases but fails edge cases.
- Refactor must preserve behavior while changing architecture.
- Cache invalidation bug.
- Migration compatibility issue.
- Race condition or concurrency bug.
- API behavior inconsistent across layers.

Example ideas:

1. A cache layer returns stale values after partial invalidation because namespace and key normalization disagree.
2. A file watcher misses changes after atomic rename because it tracks paths instead of inodes.
3. A migration runner applies migrations correctly on fresh databases but fails on legacy snapshots.
4. A CLI parser handles flags individually but fails when config file defaults and env vars interact.
5. A background job scheduler loses delayed jobs after restart because persisted timestamps are parsed in local time.

Hardening knobs:

- Add cross-file interactions.
- Require preserving existing behavior.
- Add concurrency or restart state.
- Include old and new data formats.
- Test both fresh and legacy workflows.

## `machine-learning`

Use for training, fine-tuning, inference, evaluation, data pipelines, and ML dependency workflows.

Strong patterns:

- Data loader silently shuffles labels.
- Evaluation metric computed on wrong split.
- Inference batch padding changes outputs.
- Training checkpoint resume loses scheduler state.
- Model export works but runtime inference changes preprocessing.

Example ideas:

1. A training pipeline reports high validation accuracy because labels are shifted during dataset caching.
2. A model export script creates ONNX output but inference results differ because normalization is applied twice.
3. A batch inference tool produces correct results for batch size 1 but wrong results for padded batches.
4. A checkpoint resume workflow restores model weights but not optimizer and scheduler state.
5. An evaluation script computes macro-F1 incorrectly when a class is absent in one split.

Hardening knobs:

- Use small deterministic datasets.
- Seed randomness.
- Avoid long training.
- Test metric correctness, not model quality.
- Keep dependencies preinstalled.

## `debugging`

Use for identifying, diagnosing, and fixing errors in codebases, scripts, or configurations.

Strong patterns:

- Failing tests have multiple root causes.
- Logs point to symptoms, not causes.
- Bug appears only under certain state.
- Fix must preserve existing behavior.
- Misconfiguration and code bug interact.

Example ideas:

1. A Python test suite fails only when run as a whole because tests share mutable module-level state.
2. A Go service crashes after reload because config validation mutates the default config object.
3. A Bash backup script silently succeeds even when `rsync` fails inside a pipeline.
4. A Java app throws a null pointer only for legacy config because defaults are applied after validation.
5. A C program passes small tests but corrupts memory when input lines exceed the initial buffer.

Hardening knobs:

- Include misleading logs.
- Include more than one bug.
- Require reproducing failure.
- Require fixing root cause.
- Test regressions.

## `security`

Use for cryptography, authentication, permissions, vulnerabilities, reverse engineering, and secure configuration.

Strong patterns:

- Auth bypass in edge-case route.
- SQL injection in secondary query path.
- Insecure token validation.
- Permission check occurs after side effect.
- Cryptographic misuse.
- Binary/reverse-engineering puzzle with fixable vulnerability.

Example ideas:

1. A local API validates JWT signature but accepts tokens with the wrong audience and expired timestamps.
2. A report search endpoint parameterizes one SQL query but interpolates a secondary sort clause unsafely.
3. A file-serving CLI normalizes paths incorrectly and allows traversal through symlinks.
4. A password reset flow invalidates tokens only after successful reset, allowing replay after validation errors.
5. A TLS config generator enables secure ciphers for the main server but leaves the health endpoint on weak settings.

Hardening knobs:

- Use local mocked services only.
- Include exploit-style tests.
- Test both blocked attack and valid behavior.
- Avoid requiring real offensive infrastructure.
- Keep scope narrow and safe.

## `scientific-computing`

Use for numerical computation, simulations, scientific libraries, and research workflows.

Strong patterns:

- Solver stable only for uniform inputs.
- Boundary conditions applied inconsistently.
- Units conversion bug.
- Floating-point tolerance problem.
- Checkpoint/restart changes results.
- Vectorized implementation changes semantics.

Example ideas:

1. A finite-difference wave solver is stable for square grids but diverges for anisotropic grid spacing.
2. A chemistry data pipeline mixes Celsius and Kelvin in one branch and corrupts derived reaction rates.
3. A numerical integration routine handles uniform timesteps but misweights non-uniform samples.
4. A simulation restart flow reloads state arrays but not boundary-condition metadata.
5. A vectorized NumPy optimization changes NaN handling and breaks downstream statistics.

Hardening knobs:

- Use invariants instead of exact floating equality.
- Include non-uniform inputs.
- Include restart/checkpoint cases.
- Test conservation laws or monotonicity.
- Keep runtimes short.

## Subcategory Idea Patterns

### `long_context`

Good ideas:

- Agent must read a 50k+ token technical spec and implement one rule buried in context.
- Agent must reconcile contradictions across a long meeting transcript.
- Agent must infer schema behavior from a large documentation dump.
- Agent must update code according to a long internal architecture proposal.

Rules:

- File must be at least 50k tokens.
- Must require semantic understanding.
- Must not be solvable with keyword search alone.

### `tool_specific`

Good ideas:

- FFmpeg command pipeline produces wrong audio/video synchronization.
- ImageMagick transformation preserves dimensions but loses alpha channel.
- Graphviz layout fails because generated DOT uses invalid escaping.
- QGIS script loads shapefile but loses projection metadata.
- MLFlow/WandB tracking logs metrics under inconsistent run IDs.

Rules:

- Tool should be specialized.
- Agent should need actual tool knowledge.
- Tests should verify generated artifact behavior or metadata.

### `api_integration`

Good ideas:

- Local API has inconsistent validation across endpoints.
- Mock service schema changed and client integration breaks.
- API pagination works for first page but drops final page.
- Retry logic duplicates POST side effects.
- Error response schemas are inconsistent.

Rules:

- API source is inside the environment.
- No live API calls.
- Agent interacts via terminal.
- Avoid overusing FastAPI.

### `db_interaction`

Good ideas:

- Migration works on empty DB but fails on legacy DB.
- Query double-counts rows due to join cardinality.
- Transaction retry logic commits partial updates.
- Vector search index uses wrong metadata filter.
- NoSQL aggregation ignores missing nested fields.

Rules:

- Use an actual DB engine where possible.
- Do not make it solvable by reading CSVs.
- Tests should verify DB state through queries.

### `ui_building`

Good ideas:

- UI form submits but fails validation feedback and accessibility roles.
- React state updates visually but not in persisted model.
- Filter/sort UI desynchronizes URL query params.
- Dashboard chart renders but uses wrong aggregation.
- Modal keyboard navigation traps focus incorrectly.

Rules:

- Verify with Playwright.
- Test visible behavior and interactions.
- Avoid screenshot-only brittle tests.

## Idea Hardening Checklist

For each idea, ask:

- Does it require at least 5 terminal commands?
- Does the agent need to inspect multiple files or artifacts?
- Is there a clear deterministic final state?
- Can tests verify behavior, not implementation?
- Is there a realistic root cause or task goal?
- Is it novel compared with existing tasks?
- Can it run without external network access?
- Can the oracle derive the answer deterministically?
- Can a malicious agent hardcode or edit data to pass?
- Would a human engineer find it interesting or useful?
- Is the difficulty due to reasoning, not ambiguity?
- Are there meaningful edge cases?
- Is the prompt concise and human-like?

## Turning an Idea into a Task Specification

### Step 1: Define the real-world story

A real user has a broken pipeline/service/tool and wants it fixed.

### Step 2: Define the initial state

Include:

- Files
- Configs
- Data
- Broken tests
- Logs
- Expected existing behavior

### Step 3: Define the target state

Include:

- Output files
- Passing behavior
- Correct API responses
- Correct database state
- Correct CLI behavior
- Preserved existing behavior

### Step 4: Define hidden/final tests

Tests should check:

- Main success path
- Edge cases
- Regression behavior
- Anti-cheating properties
- Deterministic ordering/schema

### Step 5: Define oracle solution

The oracle should:

- Inspect relevant state
- Make required edits
- Derive outputs
- Verify behavior
- Be deterministic

### Step 6: Check difficulty

Estimate:

- Number of steps
- Number of files
- Domain/tool knowledge
- Debugging subtlety
- Edge cases
- Agent failure modes

## Strong Seed Examples

### Restart-safe ingestion pipeline

Category: `data-processing`

```text
A JSONL ingestion pipeline in `/app/ingest` resumes from checkpoints but skips one record after a crash when the previous batch ended on a malformed line. Fix checkpoint accounting so repeated interrupted runs produce exactly the same normalized output as a clean run.
```

### Multi-stage Docker artifact mismatch

Category: `build-and-dependency-management`

```text
The project in `/app` builds a CLI in a multi-stage Docker setup, but the runtime image contains an older binary generated from a stale target path. Fix the build configuration so the packaged CLI reports the correct version and executes the new subcommand.
```

### Legacy database migration

Category: `software-engineering` or `db_interaction`

```text
The migration runner in `/app/db` works on a fresh SQLite database but fails on the provided legacy snapshot because it assumes a column was created by an earlier migration. Fix the migration sequence so both fresh and legacy databases end with the same schema and data.
```

### Service permission bug

Category: `system-administration`

```text
The worker service under `/app/service` runs manually but fails under the provided service user because runtime directories and environment defaults are inconsistent. Fix the service setup so it starts cleanly and writes logs/data only under the intended paths.
```

### Batch inference padding bug

Category: `machine-learning`

```text
The batch inference script in `/app/infer` returns correct labels for batch size 1 but changes predictions when examples are padded into larger batches. Fix preprocessing or masking so batched and single-example inference agree on the provided deterministic model.
```

### Auth bypass in local API

Category: `security`

```text
The local API in `/app/server` blocks unauthenticated requests on normal routes but allows a crafted path variant to access the same handler. Fix routing/auth normalization so protected resources stay protected without breaking valid requests.
```

### Numerical solver boundary issue

Category: `scientific-computing`

```text
The solver in `/app/sim` conserves mass on uniform grids but loses mass on non-uniform spacing with mixed boundary conditions. Fix the update and boundary handling so conservation invariants hold across the provided cases.
```

### Graphviz escaping bug

Category: `tool_specific`

```text
The diagram generator in `/app/diagram` emits DOT files that render for simple node labels but fail when labels contain quotes, arrows, or newlines. Fix escaping and generation so Graphviz renders all provided cases and preserves label text.
```

## Anti-Idea Checklist

Reject or revise ideas that are:

- Solvable with one command.
- Based on a common tutorial.
- Mostly about typing boilerplate.
- Impossible to test deterministically.
- Dependent on network/API keys.
- Dependent on latency or timing.
- Ambiguous about success.
- Too similar to existing benchmark tasks.
- Only hard because the prompt is long.
- Only hard because requirements are hidden.
- Solvable by hardcoding visible expected output.
- Solvable by editing input/expected data.
- Uninteresting to real developers.

## Idea Review Template

```md
## Task idea: <name>

Category: `<category>`
Subcategories: `<subcategories or none>`
Target difficulty: easy | medium | hard

### Real-world story
<What is broken or needed?>

### Initial state
<Files, services, data, configs, failing behavior>

### Required outcome
<Final behavior or artifact>

### Why it is multi-step
<Commands/files/states the agent must work through>

### Why agents may fail
<Likely failure modes>

### Test strategy
<Deterministic tests and edge cases>

### Anti-cheating plan
<How tests avoid hardcoding or data editing>

### Oracle sketch
<High-level deterministic solve path, without prompt-style hints>
```

## Category Balance Guidance

When generating a bank of ideas:

- Avoid overusing one category.
- No single category should dominate.
- Try to include at least four categories meaningfully.
- Prefer diversity in tooling, languages, codebase shapes, failure modes, verification methods, data formats, and runtime environments.

Avoid creating many tasks that are just:

- “Fix a Python function”
- “Build a FastAPI endpoint”
- “Parse a CSV”
- “Run pytest”
- “Change config value”

## Final Idea Selection Checklist

- [ ] The task has a realistic engineering story.
- [ ] The task is novel.
- [ ] The task has a deterministic final state.
- [ ] The task can be solved without internet.
- [ ] The task requires multi-step reasoning.
- [ ] The task has at least one meaningful edge case.
- [ ] The task can be tested behaviorally.
- [ ] The oracle can solve it deterministically.
- [ ] The NOP agent would fail.
- [ ] The prompt can be concise.
- [ ] The task does not reveal hints.
- [ ] The expected difficulty is plausible.
