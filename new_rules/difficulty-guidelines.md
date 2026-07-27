# Project Terminus Difficulty Guidelines

Task difficulty is determined by accuracy when run against frontier AI models. This guide helps you design tasks at the right difficulty level.

## Benchmark model upgrade

Difficulty-check models were upgraded:

| Previous | Current |
|---|---|
| GPT-5.2 with Codex agent | **GPT-5.5** with Codex agent |
| Claude Opus 4.6 with Claude Code agent | **Claude Opus 4.8** with Claude Code agent |

**EASY / MEDIUM / HARD thresholds are unchanged** — only the benchmark models changed. Because the new models are stronger, tasks that previously rated MEDIUM or HARD may land differently; calibrate accordingly.

**GPT-5.5** is now available in the EC CLI (`stb harbor run -m @openai/gpt-5.5`).

## Difficulty levels

Difficulty is calculated from accuracy across two evaluation models. The threshold that applies depends on the tier:

| Difficulty | Threshold | Meaning |
|---|---|---|
| **Hard** | Accuracy ≤ 20% on the **best** model, OR accuracy ≤ 20% on the **worst** model | Requires deep expertise, multi-step reasoning, or niche knowledge |
| **Medium** | 20% < accuracy ≤ 60% on the **worst** model | Moderate complexity, some domain knowledge |
| **Easy** | 60% < accuracy ≤ 80% on the **worst** model | Straightforward but still non-trivial |
| **Rejected** | Worst model accuracy > 80% | Too easy to be useful as training signal |

**Important:** Tasks where the worst model scores above 80% will not be accepted.

### Why "best" vs "worst" model?

Both models are run against every task (5 runs each). The **worst** model sets the difficulty floor for most tasks: if even the weaker model can solve it most of the time, the task is Easy. The **best** model matters for the hardest tasks: a task where the strongest model still only scores ≤ 20% earns Hard difficulty even if the worst model also struggles, because the failure isn't just a weak-model artifact.

## Evaluation process

Each task is evaluated against:

- **GPT-5.5** with Codex agent
- **Claude Opus 4.8** with Claude Code agent

5 runs each to determine average accuracy.

## Core difficulty principle

A good task is one that an expert human can solve confidently, but that challenges or stumps current AI coding agents.

The task should require real engineering reasoning, not:

- Trivia
- Memorization
- Trick wording
- Hidden impossible requirements
- Excessive instruction following
- Brittle test exploitation

## Hard tasks (≤ 20% on best or worst model)

Hard tasks usually require one or more of:

- Deep domain expertise
- 10+ sequential reasoning or implementation steps
- Subtle debugging and root-cause analysis
- Niche tools, libraries, or languages
- Obscure but public documentation
- Complex stateful workflows
- Bespoke rules hidden among common patterns
- Multi-file discovery
- Non-obvious interactions between components

Good hard-task patterns:

- Debug a system where symptoms appear in one layer but the root cause is elsewhere.
- Fix a multi-file service where tests fail only under realistic state transitions.
- Repair a scientific computation or simulation with subtle numerical issues.
- Resolve a build or dependency issue involving conflicting version constraints.
- Implement domain-specific behavior where common assumptions are wrong.
- Fix a checkpoint/restart workflow that fails only with specific data shapes.
- Combine configuration, code changes, and verification into one task.

Hardening techniques:

- Add genuine multi-step workflows.
- Require agents to inspect several files.
- Include subtle edge cases.
- Use niche but publicly available domain knowledge.
- Use debugging tasks where the root cause is not obvious.
- Add bespoke rules that must be inferred from the repo or docs.
- Require environment interaction, not just code editing.
- Require verification through commands or artifacts.

Avoid fake difficulty:

- Ambiguous requirements
- Missing data
- Random behavior
- Flaky tests
- Time-dependent behavior
- Unavailable external services
- Contradictory instructions

## Medium tasks (20–60% on worst model)

Medium tasks usually involve:

- 5–10 steps
- Some domain knowledge
- Familiar but non-trivial tooling
- Clear requirements with a non-obvious solution
- Edge cases that require careful handling
- Configuration details that are easy to miss

Good medium-task patterns:

- Combine two or three familiar concepts.
- Add a realistic edge case.
- Include a broken config file and one code bug.
- Require reading logs and updating a small codebase.
- Require generating an output artifact with exact schema.
- Require fixing a workflow across CLI, config, and tests.

Medium-task techniques:

- Use common technologies but combine them in non-obvious ways.
- Include one hidden-but-fair interaction.
- Make the agent verify correctness with tests or commands.
- Include enough complexity that one-shot pattern matching is unlikely.

## Easy tasks (60–80% on worst model)

Easy tasks are allowed only if still non-trivial.

They should require:

- At least 3–5 steps
- Clear success criteria
- Deterministic tests
- A small but real engineering challenge

Good easy-task patterns:

- Standard task with one or two tricky aspects.
- Well-known problem with specific constraints.
- Setup/configuration task with multiple requirements.
- Small bug fix requiring inspection and verification.

Easy tasks must not be:

- One-liners
- Single-command tasks
- Common tutorial exercises
- Simple API calls
- Pure string manipulation with no context
- Solvable by obvious pattern matching

## Minimum Multi-Step Expectation

Tasks should generally require at least 5 terminal commands.

They should involve:

- Inspecting files or logs
- Running or understanding failures
- Editing files
- Re-running checks
- Handling intermediate state
- Verifying final behavior

A task is too simple if the agent can solve it with:

- One command
- One file edit with no discovery
- A common tutorial answer
- Directly copying expected output
- Hardcoding a value from visible tests

## Good Failures vs. Bad Failures

Good failures indicate difficulty. Bad failures indicate task defects.

Good failures:

- Agent missed a subtle edge case.
- Agent misunderstood a multi-file interaction.
- Agent fixed the symptom but not the root cause.
- Agent failed to inspect enough context.
- Agent made an incomplete implementation.
- Agent mishandled environment state.
- Agent did not verify its fix.

Bad failures:

- Instructions were ambiguous.
- Tests expected behavior not described or implied.
- Required information was unavailable.
- Environment was broken.
- Dependencies were missing.
- Task required network/API credentials.
- Success depended on luck or timing.
- Tests were flaky or hardware-dependent.
- The oracle could not pass.

## Common Ways Tasks Become Too Easy

A task is likely too easy if it has:

- Single-step solution
- Obvious debugging pattern
- Common tutorial topic
- Simple API usage
- One small function implementation
- No multi-file context
- No environment interaction
- No meaningful edge cases
- Public visible tests revealing the answer
- Expected output that can be hardcoded
- Prompt that tells the agent exactly what to change
- Hints that describe the root cause

Too-easy examples:

```md
Write a function that reverses a string.
```

```md
Run the test suite.
```

```md
Change port 8080 to 3000.
```

## Common Ways Tasks Become Unfair

A task is unfair if it has:

- Impossible requirements
- Ambiguous success criteria
- Unavailable information
- Contradictory requirements
- External API dependencies
- Network-only data
- Time-dependent behavior
- Randomness without seeds
- Hardware-dependent latency checks
- Broken Docker setup
- Missing dependencies
- Tests that check hidden requirements
- Oracle/agent conditional testing differences

Unfair examples:

```md
Make this code better.
```

```md
Build a web scraper.
```

```md
Query the Twitter API to get trending topics.
```

## Difficulty testing workflow

### Step 1: Run against oracle agent

```bash
harbor run -a oracle -p <task-folder>
```

This should PASS. If it doesn't, your task may have issues.

### Step 2: Run against real agents

```bash
# GPT-5.5 (EC CLI)
stb harbor run -m @openai/gpt-5.5 -p <task-folder>

# Claude Opus 4.8
stb harbor run -m @anthropic/claude-opus-4-8 -p <task-folder>
```

Run at least 2–3 times against each model to gauge pass rate. Remember that the **worst** model's pass rate is what determines Easy/Medium for most tasks.

### Step 3: Analyze failures

Look for:

- Is the failure for a good reason (task difficulty)?
- Or a bad reason (unclear instructions, broken environment)?

**Good failures:** agent misunderstood complexity, missed edge case, fixed symptom not root cause.

**Bad failures:** ambiguous requirements, environment issues, missing dependencies.

Use these observations to tune the task.

## Adjusting difficulty

### To Make a Task Harder

Add:

- More required reasoning steps
- Multi-file discovery
- Root-cause debugging
- Niche domain knowledge
- Niche tool usage
- Stateful workflows
- Edge cases
- Bespoke rules
- Multiple interacting bugs
- Config + code interactions
- Input variety
- Restart/checkpoint or migration scenarios

Do not make harder by:

- Hiding required information
- Adding ambiguity
- Making tests flaky
- Requiring external services
- Using impossible thresholds
- Overloading the prompt with many arbitrary requirements

### To Make a Task Easier

Reduce:

- Step count
- Number of interacting components
- Number of edge cases
- Tooling complexity
- Codebase size
- Required domain knowledge

Clarify:

- Required output format
- Relevant paths
- Success criteria
- Constraints

Be careful: adding hints can make the task invalid if they reveal the solution.

## Difficulty by Category

### `system-administration`

Easy: configure one service or file with clear requirements.

Medium: diagnose service startup failure involving config, permissions, and logs.

Hard: multi-service environment with subtle process, network, permission, or startup-order issues.

### `build-and-dependency-management`

Easy: fix a clear missing dependency or command.

Medium: resolve build config and version mismatch across a small project.

Hard: multi-language or multi-stage build with transitive dependency conflicts and reproducibility requirements.

### `data-processing`

Easy: transform one data format with clear schema.

Medium: aggregate multiple files with edge cases and validation.

Hard: reconstruct a pipeline with corrupted data, schema drift, checkpoints, or large inputs.

### `debugging`

Easy: fix one obvious failing test.

Medium: diagnose a failing suite with several related bugs.

Hard: root cause spans concurrency, state, environment, or non-obvious interactions.

### `software-engineering`

Easy: implement a small feature with tests.

Medium: implement or refactor across multiple files with edge cases.

Hard: repair architecture-level behavior, concurrency, caching, migrations, or compatibility.

### `machine-learning`

Easy: fix inference script or data loader.

Medium: debug training/evaluation pipeline.

Hard: diagnose subtle model/data/metric mismatch or reproducibility issue.

### `security`

Easy: fix obvious insecure config.

Medium: find and patch a vulnerability with tests.

Hard: reverse engineer, exploit-validate, or fix subtle auth/crypto/permission issue.

### `scientific-computing`

Easy: fix a formula or input shape bug.

Medium: debug numerical routine with boundary cases.

Hard: repair stability, convergence, non-uniform grids, checkpointing, or scientific reproducibility.

## Difficulty Checklist

- [ ] Oracle passes.
- [ ] NOP fails.
- [ ] Task is multi-step.
- [ ] Task requires reasoning, not just pattern matching.
- [ ] Requirements are clear.
- [ ] Tests are deterministic.
- [ ] Tests cover all explicit requirements.
- [ ] Tests include critical edge cases.
- [ ] No external network/API dependency.
- [ ] No hidden impossible requirement.
- [ ] No latency-based pass condition.
- [ ] No answer is visible in tests, Dockerfile, or data.
- [ ] Model failures are due to real task difficulty.
- [ ] Worst-model accuracy is ≤ 80%.
