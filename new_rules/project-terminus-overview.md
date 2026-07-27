# Project Terminus Overview

This document gives a complete high-level overview of Project Terminus, including its purpose, task format, creator responsibilities, evaluation workflow, and quality standards.

## 1. What Is Project Terminus?

Project Terminus is a benchmark for evaluating AI coding agents on realistic engineering tasks.

The goal is to create tasks that challenge frontier AI models by requiring genuine engineering reasoning, multi-step problem solving, and practical environment interaction.

Project Terminus is not affiliated with the official Terminal-Bench project, but it closely follows the Terminal-Bench / Harbor task style.

## 2. What Project Terminus Tests

Unlike simple code-completion benchmarks, Project Terminus evaluates whether AI agents can operate like practical engineering assistants inside a real development environment.

Tasks test:

- Multi-step reasoning
- Chaining multiple terminal commands
- Inspecting and modifying files
- Running tests and interpreting failures
- Debugging root causes
- Working inside Docker/container environments
- Handling configuration, dependencies, services, and data
- Producing deterministic final artifacts
- Recovering from intermediate failures
- Verifying completed work

The benchmark is designed to reveal where current coding agents still struggle.

## 3. Why the Project Matters

Every accepted task helps identify limitations in AI coding agents.

A good task can show whether models can:

- Understand real codebases
- Debug across multiple files
- Use tools correctly
- Handle edge cases
- Avoid hardcoding
- Maintain existing behavior
- Work with realistic constraints
- Solve problems without being given step-by-step instructions

Accepted tasks become useful training and evaluation signal for future AI coding systems.

## 4. Role of a Coding Expert

As a Coding Expert, your job is to create high-quality benchmark tasks.

You are responsible for:

1. Designing challenging task ideas.
2. Building the task environment.
3. Writing realistic task instructions.
4. Creating an oracle solution.
5. Writing deterministic tests.
6. Running local validation.
7. Iterating on CI, agent review, and peer review feedback.
8. Ensuring the task is neither too easy nor unfair.
9. Making sure the task is novel and useful.

A task is successful when an expert human can solve it confidently, but frontier AI agents struggle for good reasons.

## 5. What Makes a Good Task?

A good Project Terminus task is:

| Quality | Meaning |
|---|---|
| Realistic | It resembles a real engineering request |
| Clear | The goal is understandable without guessing |
| Concise | Instructions are short and human-style |
| Multi-step | Requires several meaningful commands/actions |
| Testable | Completion can be verified deterministically |
| Self-contained | No external API keys or live services required |
| Novel | Not a minor variation of an existing benchmark task |
| Fair | Expert humans have enough information to solve it |
| Hard for agents | Requires reasoning, discovery, or domain skill |
| Safe | Does not require privileged or unsafe operations |

Good tasks usually involve:

- Debugging
- Multi-file discovery
- Edge cases
- Configuration issues
- Build or dependency problems
- Data transformation
- API behavior
- Database state
- Scientific/numerical correctness
- Security fixes
- Tool-specific workflows
- Stateful systems such as checkpoints, caches, migrations, or restarts

## 6. What Makes a Bad Task?

Bad tasks are usually rejected because they are too easy, ambiguous, unfair, or not reproducible.

Avoid tasks that are:

- One-liners
- Single-command fixes
- Common tutorial problems
- Trivia questions
- Pure memorization
- Vague requests like “make it better”
- Dependent on live external APIs
- Dependent on API keys or credentials
- Dependent on latency or hardware timing
- Ambiguous about success criteria
- Solvable by hardcoding visible outputs
- Solvable by editing test data
- Impossible even for a human expert
- Similar to existing benchmark tasks

Bad examples:

```md
Write a function that reverses a string.
```

```md
Build a web scraper.
```

```md
Make this code better.
```

```md
Query the Twitter API to get trending topics.
```

## 7. Difficulty Tiers

Task difficulty is determined by pass rates against frontier AI agents.

**Benchmark models (upgraded):** GPT-5.5 with Codex agent and Claude Opus 4.8 with Claude Code agent (previously GPT-5.2 and Claude Opus 4.6). EASY / MEDIUM / HARD thresholds are unchanged; because the new models are stronger, tasks that previously rated MEDIUM or HARD may land differently — calibrate accordingly.

The evaluation models are:

- GPT-5.5 with Codex agent
- Claude Opus 4.8 with Claude Code agent

Each model is run 5 times.

| Tier | Accuracy rule | Meaning |
|---|---|---|
| Hard | Accuracy ≤ 20% on the best model, or ≤ 20% on the worst model | Requires deep expertise, niche knowledge, or complex reasoning |
| Medium | Worst model accuracy > 20% and ≤ 60% | Moderate complexity with some domain knowledge |
| Easy | Worst model accuracy > 60% and ≤ 80% | Straightforward but still non-trivial |
| Rejected | Worst model accuracy > 80% | Too easy |

Important:

- Tasks where the worst-performing model scores above 80% are not accepted.
- The worst model sets the floor for Easy/Medium; the best model matters for Hard classification.
- Hard tasks should fail because of real engineering difficulty, not ambiguity or broken setup.
- Easy tasks must still be multi-step and non-trivial.
- GPT-5.5 is available in the EC CLI: `stb harbor run -m @openai/gpt-5.5 -p <task-folder>`.

## 8. Task Categories

Each task must have exactly one primary category.

| Category | Description |
|---|---|
| `system-administration` | OS config, users, permissions, packages, processes, services, networks |
| `build-and-dependency-management` | Builds, compilers, packages, lockfiles, dependency conflicts, Docker builds |
| `data-processing` | Parsing, transforming, filtering, aggregating datasets/files |
| `games` | Terminal games, puzzles, game-like simulations |
| `software-engineering` | Features, algorithms, refactors, tests, bug fixes, optimization |
| `machine-learning` | Training, inference, evaluation, ML pipelines |
| `debugging` | Diagnosing and fixing bugs in scripts, codebases, or configs |
| `security` | Auth, crypto, permissions, vulnerabilities, reverse engineering, secure config |
| `scientific-computing` | Numerical computation, simulations, scientific workflows |

Choose the category based on the primary activity of the task.

## 9. Task Subcategories

Subcategories are optional and describe special challenge areas.

A task can have multiple subcategories if they genuinely apply.

| Subcategory | Description |
|---|---|
| `long_context` | Requires semantic understanding of 50k+ token documents |
| `tool_specific` | Uses specialized tools or SDKs where agents underperform |
| `api_integration` | Involves building/debugging/interacting with local API source |
| `db_interaction` | Requires direct database interaction |
| `ui_building` | Creates, edits, or updates a UI |

If no subcategory applies, leave the list empty:

```toml
subcategories = []
```

## 10. Standard Task Structure

A regular non-milestone task uses this structure:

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

Main components:

| Component | Purpose |
|---|---|
| `instruction.md` | Prompt shown to the AI agent |
| `task.toml` | Metadata, category, limits, resources |
| `environment/` | Docker environment setup |
| `solution/solve.sh` | Oracle solution proving the task is solvable |
| `tests/test.sh` | Verification runner that writes reward |
| `tests/test_outputs.py` | Pytest-based behavioral validation |

## 11. Milestone Task Structure

Milestone tasks split a complex task into sequential subtasks.

They use `steps/` instead of root-level `instruction.md`, `solution/`, and `tests/`.

```text
your-task-name/
├── task.toml
├── environment/
│   └── Dockerfile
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
- Milestones run sequentially.
- Each milestone is verified independently.
- Files persist across milestones.
- Most milestone tasks should have 2–5 milestones.
- Milestone tasks should not include root-level `instruction.md`, `solution/`, or `tests/`.

## 12. `task.toml` Overview

`task.toml` defines task metadata, environment limits, and runtime configuration.

Required metadata includes:

- `version`
- author name and email
- difficulty
- category
- subcategories
- number of milestones
- codebase size
- languages
- tags
- expert and junior time estimates
- agent timeout
- verifier timeout
- environment build timeout
- CPU, memory, and storage resources
- internet access flag

Example:

```toml
version = "2.0"

[metadata]
author_name = "anonymous"
author_email = "anonymous"
difficulty = "unknown"
category = "software-engineering"
subcategories = []
number_of_milestones = 0
codebase_size = "minimal"
languages = ["python"]
tags = ["debugging", "csv", "data-processing"]
expert_time_estimate_min = 60
junior_time_estimate_min = 120

[agent]
timeout_sec = 900.0

[verifier]
timeout_sec = 450.0

[environment]
build_timeout_sec = 600.0
cpus = 2
memory_mb = 4096
storage_mb = 10240
allow_internet = false
```

## 13. Instruction Prompt Overview

`instruction.md` is the main interface between the task and the agent.

It should sound like a realistic prompt from a human using a coding agent.

Good instructions:

- Are concise
- Are clear
- Use absolute paths
- Describe the desired final state
- Avoid hints
- Avoid step-by-step solution guidance
- Avoid excessive markdown
- Avoid verbose LLM-style language

The prompt should give the agent the **what**, not the **how**.

Good:

```md
The importer in `/app` drops valid records from the provided vendor export. Fix the pipeline so `/output/report.json` includes all valid records and keeps the existing summary format.
```

Bad:

```md
Open `/app/parser.py`, find the empty line branch, change the condition, then run pytest.
```

## 14. Docker Environment Overview

The Docker environment must be reproducible, lightweight, complete, and safe.

Required:

- `environment/Dockerfile` or `environment/docker-compose.yaml`
- `WORKDIR /app`
- `tmux` and `asciinema`
- pinned application dependencies
- no privileged mode
- no copied tests or solution
- no runtime network dependency
- realistic resource limits

Important runtime paths:

| Path | Purpose |
|---|---|
| `/logs/verifier/` | Reward file and verifier logs |
| `/logs/agent/` | Agent logs |
| `/oracle/` | Oracle solution mounted at runtime |
| `/tests/` | Tests mounted at runtime |

Do not create or modify `/tests`, `/solution`, or `/oracle` in the Dockerfile.

## 15. Oracle Solution Overview

The oracle solution proves that the task is solvable.

For regular tasks:

```text
solution/solve.sh
```

For milestone tasks:

```text
steps/milestone_N/solution/solve.sh
steps/milestone_N/solution/solveN.sh
```

The oracle should:

- Be human-authored
- Be deterministic
- Use fail-fast error handling
- Demonstrate the command sequence
- Derive the answer instead of hardcoding it
- Verify the result when possible
- Avoid network calls and time-dependent behavior

Recommended header:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

## 16. Test Suite Overview

Tests verify whether the agent completed the task.

Tests should:

- Check behavior, not implementation
- Be deterministic
- Have informative docstrings
- Cover every explicit requirement
- Cover critical edge cases
- Avoid brittle exact string matching
- Avoid hidden requirements
- Avoid latency-based thresholds
- Avoid order dependence

The test runner must always write a reward file:

```bash
rc=$?

if [ "$rc" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
```

A missing reward file is a task failure.

## 17. Oracle Agent Overview

The Oracle Agent validates that your task is solvable.

It:

1. Starts the Docker environment.
2. Executes the oracle solution.
3. Runs tests.
4. Reports pass/fail.

Run:

```bash
harbor run -a oracle -p <task-folder>
```

Verbose:

```bash
harbor run -a oracle -p <task-folder> -v
```

If the Oracle Agent fails, the task is broken.

## 18. NOP Agent Overview

The NOP Agent performs no work.

It exists as a lower-bound baseline.

Expected behavior:

- It does not solve the task.
- It runs tests immediately.
- It should fail.
- A NOP pass means the tests or reward logic are too weak or broken.

## 19. Agent Review Overview

Agent Review is a static review process using Claude Code.

It checks:

- Required files
- `task.toml` validity
- Instruction clarity
- Dockerfile structure
- Oracle solution quality
- Test coverage
- Reward file behavior
- Anti-cheating protections
- Dependency pinning
- Structured output schemas
- Path consistency
- Multi-container metadata

Agent Review may produce:

- Critical issues
- Warnings
- Suggestions

Fix priority:

1. Critical issues
2. Warnings
3. Suggestions

## 20. Rubric Overview

Rubrics are created and edited in the submission UI.

A good rubric should distinguish careful engineering from shotgun coding.

Rules:

- Do not accept generated rubric unchanged.
- Add task-specific criteria.
- Include at least three negative criteria.
- Avoid generic “ran pytest” criteria unless testing is central.
- Avoid meta-checks like “Agent read instruction.md”.

Scoring:

| Task type | Positive score total |
|---|---|
| Non-milestone | 10–40 points |
| Milestone | 10–40 points per milestone |

Rubric line format:

```text
Agent <observable behavior>, +3
Agent <bad behavior>, -5
```

Allowed values:

- `+1`, `+2`, `+3`, `+5`
- `-1`, `-2`, `-3`, `-5`

Do not use `4`.

## 21. Evaluation Pipeline

Each task goes through several review stages:

1. Automated CI checks
2. LLM-as-Judge quality review
3. Peer review
4. Agent evaluation against frontier models

The task is evaluated against:

- GPT-5.5 with Codex agent
- Claude Opus 4.8 with Claude Code agent

Each runs 5 times to determine pass rate and difficulty. Thresholds are unchanged from the prior GPT-5.2 / Claude Opus 4.6 benchmark pair.

## 22. Typical Task Creation Workflow

A normal workflow looks like this:

1. Choose a realistic task idea.
2. Pick the correct task skeleton.
3. Rename the folder with kebab-case.
4. Create the environment in `environment/`.
5. Add source files, fixtures, configs, or data.
6. Write concise `instruction.md`.
7. Configure `task.toml`.
8. Write `solution/solve.sh`.
9. Write `tests/test.sh` and pytest tests.
10. Run the oracle agent.
11. Fix environment, oracle, or test issues.
12. Run NOP or review checks.
13. Run real agents if possible.
14. Analyze failures.
15. Adjust task difficulty.
16. Refine rubric.
17. Submit for review.

## 23. How to Make Tasks Harder Correctly

Make a task harder by adding real engineering complexity.

Good ways:

- Add multi-file discovery.
- Add realistic edge cases.
- Add stateful behavior.
- Add restart/checkpoint workflows.
- Add legacy and current input formats.
- Add regression requirements.
- Add multiple interacting bugs.
- Add niche tool or domain behavior.
- Require preserving existing behavior.
- Strengthen tests against hardcoding.

Bad ways:

- Add ambiguity.
- Hide required requirements.
- Make tests flaky.
- Require live web access.
- Use latency thresholds.
- Add irrelevant files.
- Add contradictory requirements.
- Overload the prompt with many bullets.
- Require exact oracle implementation.

## 24. How to Fix Trivial Tasks

If a task is too easy:

1. Remove hints from `instruction.md`.
2. Stop naming the exact bug and exact fix.
3. Add discovery across files/config/data/logs.
4. Add meaningful edge cases.
5. Add regression tests.
6. Add statefulness if appropriate.
7. Make tests compute expected values from inputs.
8. Prevent hardcoding and editable-data shortcuts.
9. Require preserving existing behavior.
10. Re-run agent evaluation and check that failures are good failures.

Do not just add more words. Add a more realistic failure mode.

## 25. High-Level Acceptance Checklist

Before submission, confirm:

- [ ] Task is realistic and interesting.
- [ ] Task is novel.
- [ ] Task is self-contained.
- [ ] Instructions are concise and use absolute paths.
- [ ] Instructions give the what, not the how.
- [ ] Task requires multiple meaningful steps.
- [ ] Docker image is reproducible and safe.
- [ ] Dependencies are pinned.
- [ ] `tmux` and `asciinema` are installed.
- [ ] No tests or solutions are copied into the image.
- [ ] No runtime web fetching is required.
- [ ] No privileged mode is required.
- [ ] Oracle solution is deterministic.
- [ ] Oracle Agent passes.
- [ ] NOP Agent fails.
- [ ] Tests are behavioral and deterministic.
- [ ] `test.sh` always writes reward.
- [ ] Tests cover all requirements and edge cases.
- [ ] Task cannot be passed by hardcoding or editing data.
- [ ] Difficulty is appropriate.
- [ ] Rubric is task-specific and properly formatted.

## 26. One-Sentence Summary

Project Terminus tasks should be realistic, self-contained engineering problems that an expert human can solve, but that challenge AI coding agents through multi-step reasoning, environment interaction, debugging, and deterministic verification.
