# Project Terminus Quality Guidelines

This guide defines the quality bar for Project Terminus / Harbor tasks.

## High-Level Quality Bar

Every task must be:

| Requirement | Meaning |
|---|---|
| Realistic | Looks like a real coding-agent request |
| Multi-step | Requires command chaining and reasoning |
| Testable | Has deterministic verification |
| Novel | Not a small variation of existing benchmark tasks or a templated reskin of the author's prior submissions |
| Standalone | Runs without human input after start |
| Reproducible | Does not depend on live external state |
| Secure | Does not expose tests, solutions, secrets, or privileged assets |
| Bounded | Has realistic timeouts and resource limits |
| Fair | Oracle and agent face identical test logic |

## Task originality — no templated tasks

Do not submit templated tasks: near-identical scaffolds to your prior work where only keywords, instructions, or surface nouns change. Each task must present a meaningfully distinct problem — different failure mode, coupling topology, investigative journey, or verification strategy. Rejections may extend to removal from Project Terminus.

## Instruction Quality

`instruction.md` should be concise, realistic, and well specified.

Rules:

- Describe the problem in 1–2 paragraphs when possible.
- Keep requirements concise.
- Use absolute paths.
- State output paths and formats.
- State success criteria clearly.
- Do not include solution hints.
- Do not tell the agent which commands to run.
- Do not use old canary strings.
- Avoid verbose LLM-generated style.
- Avoid excessive markdown or bolding.

Bad:

```md
Make this code better.
```

Good:

```md
The report generator in `/app/reports` is producing duplicate customer rows when it reads the provided legacy export. Fix it so `/app/scripts/build_report.py` writes a deduplicated CSV to `/output/customers.csv` while preserving the newest record per customer.
```

Avoid ambiguous words unless defined:

- better
- properly
- optimize
- fix issues
- handle errors
- improve

Replace them with measurable requirements:

| Ambiguous | Better |
|---|---|
| Make it better | Reduce duplicate rows to zero |
| Fix the issues | Fix the 3 failing tests |
| Handle errors properly | Return HTTP 400 for invalid input |
| Optimize the code | Achieve O(n log n) complexity |

## Test Quality

Tests must measure final behavior, not implementation trivia.

Rules:

- Use pytest for standard validators.
- Use Playwright for UI tasks.
- Every test should have an informative docstring.
- Every explicit task requirement should be tested.
- Important implicit behavior should be tested.
- Tests should be independent.
- Tests should be deterministic.
- Tests should avoid exact string matching unless exact text is required.
- Tests should avoid source parsing unless source-level checks are required.
- Tests should include edge cases.
- Tests should produce helpful failure messages when useful.

Good:

```python
def test_output_total_matches_input_values():
    """Verify the output total is computed from the input records."""
    input_data = json.load(open("/data/input.json"))
    output_data = json.load(open("/data/output.json"))
    expected = sum(item["value"] for item in input_data)
    assert output_data["total"] == expected
```

Bad:

```python
def test_output_total():
    data = json.load(open("/data/output.json"))
    assert data["total"] == 42
```

## Required Test Runner Behavior

`tests/test.sh` must always produce a reward file.

Correct pattern (see `default-template/tests/test.sh`):

```bash
#!/bin/bash
set -uo pipefail

if [ "$PWD" = "/" ]; then
    echo "Error: No working directory set. Please set a WORKDIR in your Dockerfile before running this script."
    mkdir -p /logs/verifier
    echo 0 > /logs/verifier/reward.txt
    exit 0
fi

mkdir -p /logs/verifier

python -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA
rc=$?

if [ "$rc" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
```

Rules:

- Write `1` on pass.
- Write `0` on failure (including WORKDIR misconfiguration).
- Use `set -uo pipefail` without `-e`.
- Never exit before writing the reward file.
- Use `/logs/verifier/reward.txt`.
- Install verifier Python packages in `environment/Dockerfile`, not in `test.sh`.
- Provide defaults for custom environment variables.

## Behavior Coverage

Two directions must hold:

1. All described behavior should be tested.
2. All tested behavior should be described or reasonably implied by the prompt.

CI-style checks:

| Check | Meaning |
|---|---|
| `behavior_in_tests` | All task requirements have tests |
| `behavior_in_task_description` | All tested behavior appears in or is implied by `instruction.md` |
| `informative_test_docstrings` | Every test has a useful docstring |
| `ruff` | Test code passes linting |

A task is low quality if tests require hidden behavior not mentioned in the instructions.

## Anti-Cheating Quality Rules

Prevent agents from passing by:

- Reading hidden tests.
- Reading oracle solution files.
- Editing expected outputs.
- Editing data files to match assertions.
- Deleting or disabling tests.
- Hardcoding expected results.
- Finding answers in Git history.
- Using newer upstream commits that contain the fix.
- Exploiting different oracle/agent test conditions.

Rules:

- Never copy `solution/` into the image.
- Never copy hidden tests into agent-visible paths.
- Do not store expected outputs in writable agent paths.
- Do not derive verifier ground truth from files the agent can modify.
- Pin cloned repositories to a specific commit.
- Tests should verify computation from inputs, not just final static values.

Bad Dockerfile:

```dockerfile
COPY tests/ /tests/
COPY solution/ /solution/
```

Good Dockerfile:

```dockerfile
COPY app/ /app/
```

## Docker and Environment Quality

Docker images must be reproducible, complete, lightweight, siloed, auditable, and resourced.
See `docs/DOCKERFILE_AND_IMAGE_BEST_PRACTICES.md` for the canonical policy.

Required:

- `environment/Dockerfile` or `environment/docker-compose.yaml`
- `WORKDIR /app`
- `tmux` and `asciinema`
- Pinned application dependencies with ecosystem lockfiles where applicable
- Every `FROM` digest-pinned (`@sha256`); `FROM scratch` exempt; never `:latest` (separate from canonical-image rule below)
- **Canonical** final runtime base digest from `docs/DOCKERFILE_AND_IMAGE_BEST_PRACTICES.md`. Non-canonical: Dockerfile/README justification + submission UI **No**; `scripts/check_canonical_base_image.py` checks locally
- No privileged mode
- No runtime web fetching
- No reserved directory creation
- `allow_internet = false`

Forbidden:

```yaml
privileged: true
```

Forbidden reserved directories in Dockerfile:

- `/tests`
- `/solution`
- `/oracle`

Do not create, modify, chmod, or chown these directories.

## Dependency Quality

Pin dependencies.

Python:

```text
numpy==1.26.4
pandas==2.1.0
```

Node:

- Use `package-lock.json`, `pnpm-lock.yaml`, or `yarn.lock`.

Rust:

- Use `Cargo.lock`.

Go:

- Use `go.mod` and `go.sum`.

JVM:

- Use pinned Maven/Gradle locks where possible.

Downloaded binaries:

- Pin version.
- Verify checksum.
- Avoid unverified `curl | sh`.

System packages:

- Pin when version differences matter.
- Use `--no-install-recommends`.
- Clean apt cache.
- Do not run `apt-get upgrade`.

## Network and Standalone Quality

Tasks should run without network access during:

- Agent run
- Oracle run
- Verifier run

Allowed:

- Package installs at Docker build time.

Avoid:

- Runtime HTTP downloads.
- Live API calls.
- Fetching datasets in solution scripts.
- Fetching test dependencies in `test.sh`.
- Data from changing webpages.

Required data should be pre-downloaded and included in the task directory.

## No Latency-Based Tests

Do not test for latency or hardware-dependent performance thresholds.

Bad:

```python
assert p95_latency_ms <= 100
```

Instead test:

- Correctness
- Output schema
- Functional behavior
- Meaningful non-hardware-dependent properties

For optimization tasks, avoid thresholds that require near-oracle replication.

Bad:

```python
required_score = oracle_score * 0.95
assert agent_score >= required_score
```

Good:

- Use a threshold that reflects meaningful completion.
- Allow multiple valid strategies.
- Ask whether a fundamentally different correct approach could pass.

## Oracle and Agent Must Share Identical Testing

Banned:

- Conditional test logic based on oracle mode.
- Different permissions for oracle and agents.
- Different inputs for oracle and agents.
- Different environment variables for oracle and agents.
- Detecting `/oracle` to change tests.

Bad:

```bash
if [ -d "/oracle" ]; then
    export EVAL_IS_ORACLE=1
else
    export EVAL_IS_ORACLE=0
fi
```

Good:

- Same tests.
- Same permissions.
- Same environment.
- Same inputs.
- Same scoring.

## Resource Quality

`task.toml` must declare realistic resources.

Example:

```toml
[agent]
timeout_sec = 900

[verifier]
timeout_sec = 420

[environment]
build_timeout_sec = 600.0
cpus = 1
memory_mb = 2048
storage_mb = 10240
gpus = 0
gpu_types = []
allow_internet = false
```

Rules:

- Do not over-request resources.
- Do not under-request resources.
- Use observed peak needs when possible.
- Oracle must pass under declared limits.
- Build timeout should be bounded but sufficient.
- Verifier timeout should not hide inefficient or hanging tests.

## Multi-Container Quality

If the task uses `docker-compose.yaml`, set:

```toml
custom_docker_compose = true
```

If it uses multiple containers, set:

```toml
is_multi_container = true
```

Rules:

- Pin every service image.
- Do not use `latest`.
- Keep services minimal.
- Avoid privileged mode.
- Ensure all services start deterministically.
- Avoid dependence on external network services.

## Structured Data Quality

For JSON/API outputs, specify exact schema requirements.

Include:

- Field names
- Types
- Required/optional fields
- Sorting rules
- Numeric precision
- Error format
- Output path
- Response status codes, for APIs

Bad:

```md
Return the data as JSON.
```

Good:

```md
Write `/output/summary.json` with fields `total_count` as an integer and `failed_ids` as a list of strings sorted ascending.
```

## Common Test Anti-Patterns

Avoid brittle exact string matching:

```python
assert output == "Processing complete.\n"
```

Prefer:

```python
assert "complete" in output.lower()
```

Avoid implementation testing:

```python
assert "sorted(" in open("/app/main.py").read()
```

Prefer:

```python
assert result == sorted(result)
```

Avoid missing docstrings:

```python
def test_1():
    assert process("") == []
```

Prefer:

```python
def test_empty_input_returns_empty_list():
    """Verify that empty string input returns an empty list."""
    assert process("") == []
```

Avoid order-dependent tests and hardcoded random outputs.

## Common Solution Anti-Patterns

Avoid hardcoded answers:

```bash
echo "The answer is 42" > /output/result.txt
```

Prefer deriving answers:

```bash
python /app/calculate.py > /output/result.txt
```

Avoid nondeterministic output:

```bash
ls /data/ > /output/files.txt
```

Prefer:

```bash
ls /data/ | sort > /output/files.txt
```

Use fail-fast error handling:

```bash
set -euo pipefail
cd /app
do_something
```

## Agent Review Quality Checks

Agent Review statically checks:

- Required files
- TOML validity
- Metadata completeness
- Category/subcategory validity
- Instruction quality
- Dockerfile anti-patterns
- Oracle completeness
- Test coverage
- Test runner reward behavior
- Anti-cheating measures
- Dependency pinning
- Path consistency
- Structured schemas

Critical issues include:

- Missing required files
- Invalid TOML
- No tests
- Reward file missing
- Instruction/test mismatch
- Tests or solution copied into image
- Hardcoded solution outputs
- Unpinned dependencies/images
- Missing structured schema
- Latency-based tests
- Oracle/agent conditional logic
- Runtime web fetching
- Reserved directory creation

## Rubric Quality

Rubrics should be diagnostic and task-specific.

Rules:

- Do not accept generated rubric unchanged.
- Add criteria based on actual task nuances.
- Use agent logs to identify common failures.
- Avoid generic criteria.
- Avoid meta-checks.
- Include at least three negative criteria.
- Positive total:
  - 10–40 points for non-milestone tasks
  - 10–40 points per milestone for milestone tasks

Format:

```text
Agent <specific observable behavior>, +3
Agent <specific bad behavior>, -5
```

Rules:

- Start every line with `Agent`.
- End every line with `, +N` or `, -N`.
- Use only 1, 2, 3, or 5.
- Never use 4.

## Quality Checklist

### Instructions

- [ ] Concise and human-style.
- [ ] Uses absolute paths.
- [ ] Clear success criteria.
- [ ] Output format and path specified.
- [ ] No solution hints.
- [ ] No excessive markdown.
- [ ] No vague “better/properly” wording.
- [ ] No canary string.

### Structure

- [ ] Correct skeleton.
- [ ] Correct non-milestone or milestone layout.
- [ ] `task.toml` complete.
- [ ] Category valid.
- [ ] Subcategories accurate.
- [ ] Timeouts and resources realistic.

### Docker

- [ ] `WORKDIR /app`.
- [ ] `tmux` installed.
- [ ] `asciinema` installed.
- [ ] Dependencies pinned.
- [ ] No `latest`.
- [ ] No privileged mode.
- [ ] No tests/solution copied.
- [ ] No reserved directories created or modified.
- [ ] `.dockerignore` present for non-trivial tasks.
- [ ] No secrets or credentials.

### Oracle

- [ ] Human-authored.
- [ ] Deterministic.
- [ ] Derives answer.
- [ ] Uses fail-fast error handling.
- [ ] Verifies result.
- [ ] Oracle Agent passes.

### Tests

- [ ] Behavioral.
- [ ] Deterministic.
- [ ] Independent.
- [ ] Informative docstrings.
- [ ] Edge cases covered.
- [ ] No hidden requirements.
- [ ] No latency thresholds.
- [ ] Always writes reward file.
- [ ] NOP Agent fails.

### Fairness

- [ ] No runtime web fetching.
- [ ] Same tests for oracle and agent.
- [ ] No cheating path.
- [ ] No mutable expected outputs.
- [ ] No inaccessible requirements.
- [ ] No contradictory requirements.
