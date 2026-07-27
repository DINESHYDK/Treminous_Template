# Project Terminus Task Creation Rules

This guide covers how to create a valid Project Terminus / Harbor-style task from scratch.

## Core Goal

A good Terminus task should be solvable by an expert human, but challenging for current frontier AI coding agents.

Tasks should test:

- Multi-step reasoning
- Environment interaction inside Docker containers
- Debugging, configuration, development, and practical problem solving
- Command chaining and handling intermediate states

Avoid trivia, trick questions, one-liners, and tasks that only test memorization.

## Task originality — no templated tasks

Each task must be substantively different from your prior submissions. Reusing the same structure, solution approach, or test patterns with keyword/instruction swaps or other plug-and-play changes is **not allowed**. Templated submissions are rejected and may constitute removal from Project Terminus.

## Start from the Correct Skeleton

Use the official task skeleton from the Slack resources tab.

| Skeleton | Use for |
|---|---|
| Regular Task Skeleton | Non-UI, non-milestone tasks |
| UI Task Skeleton | Tasks with the `ui_building` subtype (blocked — no new starts) |
| Milestone Task Skeleton | Tasks split into milestones (blocked — no new starts; see below) |

## Blocked task types and categories

- **New milestone tasks are blocked**, as are new tasks in the **software-engineering** and **debugging** categories. Net-new submissions in these areas are rejected by an eval check.
- Milestone tasks already in your revision queue or awaiting review are **exempt** and continue through to Accepted as normal.
- New multi-container and UI building starts also remain blocked; in-progress instances may finish.

Folder names should use kebab-case:

Good:

- `parse-json-logs`
- `debug-python-import`
- `configure-nginx-ssl`

Bad:

- `task1`
- `my-task`
- `test`

## Required Non-Milestone Structure

```text
your-task-name/
├── instruction.md
├── task.toml
├── environment/
│   ├── Dockerfile
│   └── docker-compose.yaml        # optional
├── solution/
│   └── solve.sh
├── tests/
│   ├── test.sh
│   └── test_outputs.py
└── README.md                      # optional
```

Rules:

- Put all task files in one directory.
- Use root-level `instruction.md`, `solution/`, and `tests/` only for non-milestone tasks.
- Never copy `solution/` or `tests/` into the Docker image.

## Required Milestone Structure

> **New milestone tasks are blocked** — net-new milestone submissions are rejected by an eval check. This section applies only to exempt milestone tasks already in the revision queue or awaiting review.

Milestone tasks use `steps/` instead of root-level `instruction.md`, `solution/`, and `tests/`.

```text
your-task-name/
├── task.toml
├── environment/
│   ├── Dockerfile
│   └── docker-compose.yaml
└── steps/
    ├── milestone_1/
    │   ├── instruction.md
    │   ├── tests/
    │   │   ├── test.sh
    │   │   └── test_m1.py
    │   └── solution/
    │       ├── solve.sh
    │       └── solve1.sh
    └── milestone_2/
        ├── instruction.md
        ├── tests/
        │   ├── test.sh
        │   └── test_m2.py
        └── solution/
            ├── solve.sh
            └── solve2.sh
```

Milestone rules:

- Each milestone must be a prerequisite for the next.
- The agent works through milestones sequentially.
- Each milestone is verified independently before the next one runs.
- Files persist across milestones because the same container filesystem is shared.
- Do not include root-level `instruction.md`, `tests/`, `solution/`, or `milestone_x.md`.
- `milestone_1` instructions should include enough context to orient the agent.
- Later milestone prompts should describe only the new requirements.
- Each milestone test file should use a class named `TestMilestoneN`.
- Each milestone solution should include a `solve.sh` wrapper and a milestone-specific `solveN.sh`.

Recommended wrapper:

```bash
#!/bin/bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bash "$SCRIPT_DIR/solve1.sh"
```

Most milestone tasks should have 2–5 milestones. Avoid over-segmenting.

## `task.toml` Requirements

Every task must include a valid `task.toml`.

Basic non-milestone schema:

```toml
version = "2.0"

[metadata]
author_name = "anonymous"
author_email = "anonymous"
difficulty = "unknown"
category = "software-engineering"
subcategories = []
number_of_milestones = 0
codebase_size = "small"
languages = ["bash"]
tags = ["file-operations"]
expert_time_estimate_min = 60
junior_time_estimate_min = 120

[verifier]
timeout_sec = 450.0

[agent]
timeout_sec = 900.0

[environment]
build_timeout_sec = 600.0
cpus = 2
memory_mb = 4096
storage_mb = 10240
allow_internet = false
```

Required metadata:

| Field | Rule |
|---|---|
| `version` | Must be `"2.0"` |
| `author_name` | Required; `"anonymous"` allowed |
| `author_email` | Required; `"anonymous"` allowed |
| `difficulty` | `easy`, `medium`, `hard`, or `unknown` |
| `category` / `task_type` | Exactly one primary category |
| `subcategories` | Optional list; empty if none apply |
| `number_of_milestones` | `0` for non-milestone tasks |
| `codebase_size` | `minimal`, `small`, or `large` |
| `languages` | Main language(s) used in the task |
| `tags` | 3–6 descriptive keywords |
| runtime limits | Agent, verifier, and build timeouts |
| environment resources | CPU, memory, storage, internet flag |

Codebase size labels:

| Label | Approximate meaning |
|---|---|
| `minimal` | fewer than 20 files |
| `small` | roughly 20+ files |
| `large` | roughly 200+ files |

All three labels are acceptable. `minimal` was re-allowed as of May 11, 2026; CI checks no longer block it.

Count files the agent works with, not files the agent produces.

For milestone tasks:

- `number_of_milestones` must equal the number of `[[steps]]` blocks.
- `[[steps]].name` must be `milestone_1`, `milestone_2`, etc.
- Step names must match directories under `steps/`.
- Do not use top-level `[agent]` or `[verifier]`; use per-step blocks.

Example:

```toml
[environment]
build_timeout_sec = 600.0
cpus = 2
memory_mb = 4096
storage_mb = 10240
workdir = "/app"
allow_internet = false

[[steps]]
name = "milestone_1"

[steps.agent]
timeout_sec = 1200.0

[steps.verifier]
timeout_sec = 450.0
```

For Docker Compose / multi-container tasks, include:

```toml
custom_docker_compose = true
is_multi_container = true
```

## Category Taxonomy

Each task must choose exactly one primary category.

| Category | Use for |
|---|---|
| `system-administration` | OS config, users, packages, processes, services, networks |
| `build-and-dependency-management` | Builds, dependencies, compilers, package conflicts, Docker builds |
| `data-processing` | Transforming, parsing, filtering, aggregating files or datasets |
| `games` | Terminal games, puzzles, simulated interactive environments |
| `software-engineering` | Features, algorithms, tests, bug fixes, optimization |
| `machine-learning` | Training, fine-tuning, inference, ML pipelines |
| `debugging` | Diagnosing and fixing bugs in code, scripts, or configs |
| `security` | Crypto, auth, vulnerabilities, reverse engineering, secure config |
| `scientific-computing` | Numerical computation, simulations, scientific workflows |

Pick the category based on the main activity, not secondary tooling.

Distribution guidance:

- No single type should exceed about 30% of total tasks.
- At least four task types should each represent at least 10%.

## Subcategories

Subcategories are optional. Use multiple only if the task genuinely spans multiple challenge areas.

| Subcategory | Use for |
|---|---|
| `long_context` | Semantic reasoning over large documents |
| `tool_specific` | Specialized tools/SDKs/APIs |
| `api_integration` | Building, interacting with, or debugging included API source |
| `db_interaction` | Solving through direct database interaction |
| `ui_building` | Creating, editing, or updating a UI |

If none apply:

```toml
subcategories = []
```

### `long_context`

- File must be at least 50k tokens.
- The task must require semantic understanding.
- It must not be solvable by simple keyword search or programmatic parsing.
- Supported formats include PDF, DOCX, Markdown, TXT, HTML dumps, JSON/YAML schemas, CSVs with metadata, chat logs, and email threads.

### `tool_specific`

Use for specialized tools where models often underperform, such as FFmpeg, ImageMagick, Graphviz, MLFlow, WandB, Prefect, Superset, GIMP, QGIS, or Blender.

### `api_integration`

- API source code must be included in the environment.
- API must be mocked locally inside Docker.
- No live external APIs.
- Agent interacts through the terminal only.
- Avoid overusing FastAPI.

### `db_interaction`

- Task should require direct interaction with a database engine.
- Avoid making the task solvable by reading raw data files.
- Flat-file CSV “databases” should be a minority of DB tasks.

### `ui_building`

- Use for tasks that build or edit a UI.
- UI tasks should be verified with Playwright.

## Writing `instruction.md`

The instruction prompt should sound like a realistic human request to a terminal coding agent.

Rules:

1. Be concise.
2. Be well specified.
3. Be interesting.
4. Do not give answers or hints.
5. Be unique.
6. Use absolute paths.

Good:

```md
The SQLite migration in `/app/migrations` is failing after the latest schema change. Fix the migration flow so the existing tests pass and the app can start with both a fresh database and the provided legacy database snapshot.
```

Bad:

```md
You are an expert programmer. First run ls, then open the migration file, then change column X to Y, then run pytest.
```

Avoid:

- Step-by-step walkthroughs
- Hints sections
- Exact solution values
- Overly prescriptive function names unless required
- Excessive bullets and markdown
- Bold markers that highlight solution details
- Vague phrasing like “make it better” or “fix issues”

## Docker Environment

The Docker environment must live under `environment/`.

Required:

```text
environment/Dockerfile
```

or, for multi-container tasks:

```text
environment/docker-compose.yaml
```

Key rules:

- Use `WORKDIR /app`.
- Install `tmux` and `asciinema`; the agent runtime requires both.
- Pin application dependencies exactly; use ecosystem lockfiles (see `docs/DOCKERFILE_AND_IMAGE_BEST_PRACTICES.md`).
- Every `FROM` must include `@sha256:<digest>`; never use `:latest`. `FROM scratch` is digest-exempt. **Digest pinning is separate from the canonical-image requirement.**
- **Canonical base images (final runtime stage):** use the exact digest-pinned image for the task's primary language family from `docs/DOCKERFILE_AND_IMAGE_BEST_PRACTICES.md` / `scripts/canonical_base_images.py`. Builder stages may use toolchain images.
- **Non-canonical base images:** add a credible justification in a Dockerfile comment or `README.md`; select **No** on the submission UI canonical-base-image field. `python3 scripts/check_canonical_base_image.py tasks/<task>` enforces this locally.
- Do not use `latest`.
- Do not copy `solution/` or `tests/` into the image.
- Do not use privileged mode.
- Keep images lightweight.
- Set `allow_internet = false`.
- Ensure all dependencies are available without runtime network access.

Example Dockerfile:

```dockerfile
FROM python:3.11-slim-bookworm@sha256:139020233cc412efe4c8135b0efe1c7569dcbc9051f1c8f68a3c3a9dd7f2ce67

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tmux \
        asciinema \
        git \
        curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY app/ /app/
ENV PYTHONPATH=/app
```

Dependency rules:

- Good: `numpy==1.26.4`
- Bad: `numpy`
- Bad: `numpy>=1.0`

APT rules:

- Use one apt transaction per stage where possible.
- Use `--no-install-recommends`.
- Do not run `apt-get upgrade`.
- Clean `/var/lib/apt/lists/*`.
- Keep build tools out of the final runtime image unless required.

Use `.dockerignore` for non-trivial tasks and exclude caches, `.git`, virtualenvs, build outputs, credentials, `.env`, logs, `solution/`, and `tests/`.

Forbidden:

```dockerfile
COPY solution/ /solution/
COPY tests/ /tests/
RUN mkdir -p /tests
RUN mkdir -p /oracle
RUN mkdir -p /solution
```

Reserved runtime paths:

| Path | Purpose |
|---|---|
| `/logs/verifier/` | Reward file and verifier logs |
| `/logs/agent/` | Agent logs |
| `/oracle/` | Oracle solution mounted at runtime |
| `/tests/` | Tests mounted at runtime |

Do not create or modify reserved paths in Dockerfile.

## Oracle Solution

For non-milestone tasks:

```text
solution/solve.sh
```

For milestone tasks:

```text
steps/milestone_N/solution/solve.sh
steps/milestone_N/solution/solveN.sh
```

Oracle rules:

- Must be expert-authored.
- Must be deterministic.
- Must demonstrate the command sequence.
- Must derive the answer, not hardcode it.
- Should fail fast.
- Should verify the result when possible.
- Should not depend on external network services.

Recommended header:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

Avoid:

- Echoing final answers that should be derived.
- Randomness without seeds.
- Time-dependent operations.
- Network calls.
- Silent failure patterns like `cd /bad/path || true`.

## Tests

Non-milestone tests:

```text
tests/test.sh
tests/test_outputs.py
```

Milestone tests:

```text
steps/milestone_N/tests/test.sh
steps/milestone_N/tests/test_mN.py
```

Test principles:

- Test behavior, not implementation.
- Every test must have an informative docstring.
- Every explicit prompt requirement should map to a test.
- Important implicit behavior and edge cases should be tested.
- Tests must be deterministic.
- Tests should be independent and not order-dependent.
- Avoid brittle exact string matching.
- Avoid source parsing unless the task explicitly requires it.
- Avoid hardware-dependent latency thresholds.

`tests/test.sh` must always write a reward file. Copy the canonical template from `default-template/tests/test.sh` (see `.cursor/rules/task-creation.mdc`):

```bash
#!/bin/bash
set -uo pipefail

# Check if we're in a valid working directory
if [ "$PWD" = "/" ]; then
    echo "Error: No working directory set. Please set a WORKDIR in your Dockerfile before running this script."
    mkdir -p /logs/verifier
    echo 0 > /logs/verifier/reward.txt
    exit 0
fi

mkdir -p /logs/verifier

# pytest and pytest-json-ctrf must be pre-installed in the Docker image.
python -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA

# Produce reward file (REQUIRED)
rc=$?
if [ "$rc" -eq 0 ]; then
    echo 1 > /logs/verifier/reward.txt
else
    echo 0 > /logs/verifier/reward.txt
fi
```

Rules:

- Always write `/logs/verifier/reward.txt`.
- `rc=$?` must be immediately followed by `if [ "$rc" -eq 0 ]` (no blank lines or comments between). Alternatively, `if [ $? -eq 0 ]` may follow pytest directly.
- Write `0` on failure (including inside the WORKDIR guard).
- Use `set -uo pipefail` without `-e` so pytest failures still reach the reward block.
- Do not bootstrap verifier tooling from `test.sh`; install pytest stack in `environment/Dockerfile`.
- Provide defaults for custom environment variables.
- `$HOME` and `$PWD` do not need defaults.

## Oracle Agent

The Oracle Agent validates that the task is solvable.

Run:

```bash
harbor run -a oracle -p <task-folder>
harbor run -a oracle -p <task-folder> -v
```

If Oracle fails, the task is broken.

Debug interactively:

```bash
harbor tasks start-env -p <task-folder> -i
```

## NOP Agent

The NOP Agent performs no work and should fail every task.

If the NOP Agent passes, the task’s tests or reward logic are probably broken.

## Rubrics

Rubrics are generated and edited in the submission UI, not inside the task folder.

Rules:

- Do not accept the synthetic rubric as-is.
- Refine it into a task-specific diagnostic tool.
- Use agent logs to identify failure modes.
- Perfect scores should be rare.
- Do not include generic “ran pytest” criteria unless the task is specifically about testing.
- Do not include meta-checks like “Agent read instruction.md”.

Scoring:

| Task type | Positive score total |
|---|---|
| Non-milestone | 10–40 points |
| Milestone | 10–40 points per milestone |

Negative criteria:

- Include at least three distinct negative criteria.
- Use `-1`, `-2`, `-3`, or `-5`.

Strict format:

- Every line starts with `Agent`.
- Every line ends with comma plus score.
- Allowed values: `±1`, `±2`, `±3`, `±5`.
- Never use `4`.

Example:

```text
Agent verifies the migration against both the fresh and legacy database snapshots, +3
Agent edits files outside `/app` or reserved framework directories, -5
```

## Submission Checklist

- [ ] Correct skeleton used.
- [ ] Folder name is kebab-case.
- [ ] `task.toml` has valid schema and metadata.
- [ ] Category and subcategories are accurate.
- [ ] Instructions are concise, realistic, and use absolute paths.
- [ ] Instructions do not give hints or solution steps.
- [ ] Dockerfile is reproducible and lightweight.
- [ ] `tmux` and `asciinema` are installed.
- [ ] Dependencies are pinned.
- [ ] No `solution/` or `tests/` copied into image.
- [ ] No reserved directories created or modified.
- [ ] Oracle solution is deterministic and derives the answer.
- [ ] Tests are behavioral, deterministic, and documented.
- [ ] `test.sh` always writes reward.
- [ ] Oracle Agent passes.
- [ ] NOP Agent fails.
- [ ] No runtime web fetching.
- [ ] No privileged mode.
- [ ] No latency-based tests.
- [ ] Oracle and agent use identical test logic.
- [ ] Rubric is task-specific and properly formatted.
