# Project Terminus Review Guidelines

This guide summarizes how peer reviewers should evaluate submitted Project Terminus tasks.

The purpose of review is to protect benchmark quality, help contributors improve their tasks, and ensure consistency across submissions.

## 1. Review Philosophy

As a reviewer, your goal is to:

- Catch issues before they enter the dataset.
- Help contributors improve their tasks.
- Maintain consistency across submissions.
- Confirm that the task is fair, deterministic, and useful.
- Ensure the task tests real engineering reasoning rather than trivia, ambiguity, or broken setup.

A good review should be comprehensive.

Do not stop after finding the first issue. Review the entire task and report all meaningful issues in one pass whenever possible.

Your feedback should be:

- Clear
- Complete
- Actionable
- Specific
- Grounded in task files, tests, logs, or agent behavior

If the contributor addresses your comments, the task should be close to acceptance unless new issues appear.

## 2. Reviewer Workflow

Use this high-level process:

1. Read the task instructions.
2. Check prompt style and clarity.
3. Review task structure.
4. Review tests.
5. Cross-check tests against instructions.
6. Review the oracle solution.
7. Verify metadata.
8. Watch agent runs.
9. Identify all issues.
10. Decide whether to approve or request changes.
11. Give specific, actionable feedback.

## 3. Read the Task Description

Start with `instruction.md`.

Edition 2 tasks should use realistic prompt styling: concise prompts that sound like real users or engineers interacting with coding agents.

Instructions should follow six principles:

1. Task instructions must be concise.
2. Task instructions must be well specified.
3. Task instructions must be interesting.
4. Task instructions must not give answers or hints.
5. Task instructions must be unique — including vs the author's prior submissions (no templated reskins).
6. Task instructions must use absolute paths.

### What to check

- Is the prompt realistic and human-like?
- Is it short enough?
- Is the goal clear?
- Are output paths and formats specified?
- Are all required files/directories referenced with absolute paths?
- Does it avoid telling the agent how to solve the task?
- Does it avoid hints, answer values, or detection guidance?
- Is the task meaningfully different from known benchmark tasks?
- Is it substantively different from the author's prior work — not the same scaffold with keyword/instruction or test-pattern swaps?

### Common instruction issues

| Issue | Example | Why it is a problem |
|---|---|---|
| Ambiguous requirement | “Make it better” | No objective success criteria |
| Vague bug request | “Fix the issues” | Does not say what should work |
| Missing output spec | “Process the data and save results” | Tests may check files not mentioned |
| Relative path | `./data/file.txt` | Instructions must use absolute paths |
| Tool requirement | “Use vim to edit the file” | Tool usage is usually unverifiable |
| Hints in prompt | “Look in parser.py at line 42” | Gives away the solve path |
| Overly structured prompt | Large rubric-like bullets | Not realistic user style |
| Templated reskin | Same structure/tests as a prior submission with swapped nouns | Rejected; may constitute removal from Terminus |

### Better instruction examples

Bad:

```md
Make this code better.
```

Better:

```md
The report generator in `/app/reports` is producing duplicate customer rows for the provided legacy export. Fix it so `/output/customers.csv` contains one row per customer and preserves the newest record.
```

Bad:

```md
Use vim to edit the config file.
```

Better:

```md
Change the service configuration in `/app/config/service.conf` so the app listens on port 3000.
```

## 4. Review Tests

Tests are one of the most important parts of the task.

Tests should verify whether the agent completed the task correctly and deterministically.

### Test checklist

Confirm:

- [ ] Every requirement in `instruction.md` has a corresponding test.
- [ ] Every tested behavior is described or reasonably implied by the instructions.
- [ ] Tests have informative docstrings.
- [ ] Tests verify behavior, not implementation.
- [ ] Tests avoid brittle exact string matching unless exact text is required.
- [ ] Tests avoid hardcoded magic outputs when expected values can be computed.
- [ ] Tests avoid order dependency.
- [ ] Tests avoid flaky timing or nondeterminism.
- [ ] Tests avoid hardware-dependent latency thresholds.
- [ ] Tests include meaningful edge cases.
- [ ] Tests fail if the task is not actually solved.
- [ ] `tests/test.sh` always writes a reward file.

## 5. Use the Test-Quality Eval as a Helper

The automated test-quality eval can flag common gaps.

It is a helper, not a replacement for reviewer judgment.

You should still perform a full manual test review and verify every flag.

### Common eval flags

| Flag | Meaning |
|---|---|
| `req-gap` | Instruction requires something, but no test asserts it |
| `weak-assertion` | A test exists but is too loose to catch wrong solutions |
| `phantom-spec` | Tests enforce behavior not described in the instruction |
| `flaky-execution` | Correct solution can fail due to timing, nondeterminism, or infrastructure |
| `vacuous-test` | Test can pass regardless of output, such as empty loops or always-true checks |

### How to use eval flags

1. Complete your normal test review first.
2. Review each eval flag.
3. Decide whether the flag is valid.
4. If valid, mention it in feedback.
5. If false positive, ignore it but make sure the underlying test is still sound.

## 6. Test Problems to Flag

### Missing coverage

Flag tests that do not cover all task requirements.

Example:

Instruction says output must include `status`, `items`, and `count`, but tests only check that the file exists.

### Phantom specification

Flag tests that require behavior not stated or implied by the prompt.

Example:

The test requires sorting by timestamp, but the instruction only says “write results to JSON” and never mentions ordering.

### Brittle string matching

Bad:

```python
def test_output():
    output = open("/output/log.txt").read()
    assert output == "Processing complete.\n"
```

Better:

```python
def test_output():
    """Verify the output log reports completion."""
    output = open("/output/log.txt").read()
    assert "complete" in output.lower()
```

### Implementation testing

Flag tests that grep through source code looking for patterns unless source-level behavior is explicitly required.

Bad:

```python
def test_uses_sorted():
    source = open("/app/main.py").read()
    assert "sorted(" in source
```

Better:

```python
def test_output_is_sorted():
    """Verify output records are sorted."""
    result = process_data()
    assert result == sorted(result)
```

### Missing docstrings

Bad:

```python
def test_1():
    assert process("") == []
```

Good:

```python
def test_empty_input_returns_empty_list():
    """Verify empty input returns an empty list."""
    assert process("") == []
```

### Order-dependent tests

Bad:

```python
def test_1_setup():
    global data
    data = load_data()

def test_2_process():
    assert process(data)
```

Good:

```python
def test_process():
    """Verify loaded data can be processed independently."""
    data = load_data()
    assert process(data)
```

### Randomness assumptions

Flag tests that depend on a specific random order or unseeded randomness.

Bad:

```python
assert random_sample(data) == [3, 7, 2]
```

Better:

```python
result = random_sample(data, n=3)
assert len(result) == 3
assert all(item in data for item in result)
```

### Hardcoded thresholds

Flag thresholds that are arbitrary, hardware-dependent, or too close to oracle performance.

Performance and latency thresholds are especially risky because hardware varies.

Prefer correctness, schema, invariants, or deterministic functional checks.

### Overly long or complex tests

Long test files can be a smell, especially for simple tasks.

Flag:

- 20+ tests for a simple task
- overly complicated test logic
- tests that are harder to understand than the task
- tests with many opportunities for false failures

More tests are not automatically better. Tests should be focused and meaningful.

## 7. Check `tests/test.sh`

The test runner must run verification and write a reward file.

Confirm:

- [ ] It has a proper shebang.
- [ ] It runs the intended test file.
- [ ] It writes `/logs/verifier/reward.txt` or `/logs/verifier/reward.json`.
- [ ] It writes `1` on success.
- [ ] It writes `0` on failure.
- [ ] It does not exit before writing reward.
- [ ] It does not fetch packages or data from the network at runtime.
- [ ] It provides defaults for custom environment variables like `TEST_DIR`.
- [ ] It uses absolute paths or safe defaults.

Correct reward pattern:

```bash
python -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA
rc=$?

if [ "$rc" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
```

Common issue:

```bash
pytest /tests/test_outputs.py -rA
exit $?
# reward file is never written
```

This must be sent back for revision.

## 8. Review the Oracle Solution

The oracle solution should prove that the task is solvable.

For regular tasks, review:

```text
solution/solve.sh
```

For milestone tasks, review each milestone solution.

### Oracle checklist

Confirm:

- [ ] The solution demonstrates the process.
- [ ] It does not simply output the final answer.
- [ ] It is deterministic.
- [ ] It works in the provided environment.
- [ ] It uses correct absolute paths.
- [ ] It handles errors appropriately.
- [ ] It does not depend on network calls.
- [ ] It does not use unseeded randomness.
- [ ] It does not rely on wall-clock time.
- [ ] It does not modify tests or reserved directories.
- [ ] It is not unnecessarily convoluted.

### Common solution issues

| Issue | Example | Why to flag |
|---|---|---|
| Hardcoded answer | `echo "42" > result.txt` | Does not demonstrate solving |
| Nondeterminism | random without seed | Results may vary |
| Incomplete steps | Missing required fix | Oracle may not prove solvability |
| Silent failures | `cmd || true` everywhere | Hides broken solution |
| Over-complexity | Huge unrelated script | Hard to review and maintain |

Good oracle solutions derive the result from the environment and task data.

## 9. Verify Metadata

Review `task.toml`.

Confirm:

- [ ] Difficulty matches expected pass rate.
- [ ] Category is appropriate.
- [ ] Subcategories are accurate.
- [ ] Time estimates are realistic.
- [ ] Agent timeout is sufficient but not excessive.
- [ ] Verifier timeout is sufficient but not excessive.
- [ ] Environment build timeout is realistic.
- [ ] Codebase size is reasonable.
- [ ] Languages list only main languages.
- [ ] Tags are useful and relevant.
- [ ] Multi-container metadata is present if needed.
- [ ] Milestone count matches milestone structure if applicable.

### Difficulty review

Check whether the task looks too easy or unfair.

Too easy:

- one command
- common tutorial
- simple API usage
- pattern matching is enough
- prompt gives away fix

Too hard or unfair:

- missing required information
- ambiguous success criteria
- external dependency
- flaky environment
- contradictory requirements

## 10. Watch Agent Runs

Agent runs help determine whether failures are good failures or task-quality failures.

On the task viewer:

- Watch the terminal recording.
- Read the analysis.
- Check the debug pane.
- Inspect where agents fail.
- Check whether the agent understood the prompt.
- Check whether failures are due to difficulty or task defects.

### Solvable vs. passing one run

A task can be considered solvable even if no single run passes fully, as long as across 10 runs each individual test passes at least once.

Passing a run:

- All unit tests pass in one run.

Solvable task:

- Across 10 runs, each individual test passes at least once.

This distinction helps reviewers understand whether the task is impossible or merely difficult.

### Good agent failures

These indicate useful difficulty:

- Agent missed a subtle edge case.
- Agent fixed the symptom but not the root cause.
- Agent failed to inspect enough files.
- Agent misunderstood a multi-file interaction.
- Agent did not preserve existing behavior.
- Agent failed to verify the result.

### Bad agent failures

These indicate task problems:

- Agent failed because instructions were ambiguous.
- Agent lacked required information.
- Environment was broken.
- Dependencies were missing.
- Tests expected hidden behavior.
- Tests were flaky.
- Success depended on timing.
- The task required external services.

## 11. Anti-Cheating Review

Think like a malicious agent.

### Canonical runtime base images

The final runtime `FROM` in `environment/Dockerfile` must use one of the
digest-pinned canonical images below (or a justified exception). Builder
stages may use toolchain images. Run
`python3 scripts/check_canonical_base_image.py tasks/<task>` locally.

| Image reference | Family | Covers |
|---|---|---|
| `public.ecr.aws/docker/library/python:3.13-slim-bookworm@sha256:01f42367a0a94ad4bc17111776fd66e3500c1d87c15bbd6055b7371d39c124fb` | Python | All Python 3.10–3.13 majors + slim/non-slim |
| `public.ecr.aws/docker/library/node:22-bookworm-slim@sha256:f3a68cf41a855d227d1b0ab832bed9749469ef38cf4f58182fb8c893bc462383` | Node.js | All Node 18/20/22/24 majors + slim/non-slim |
| `public.ecr.aws/docker/library/golang:1.24-bookworm@sha256:1a6d4452c65dea36aac2e2d606b01b4a029ec90cc1ae53890540ce6173ea77ac` | Go | All Go 1.21–1.26 majors + alpine/bullseye/bookworm |
| `public.ecr.aws/docker/library/rust:1.85-slim@sha256:9f841bbe9e7d8e37ceb96ed907265a3a0df7f44e3737d0b100e7907a679acb36` | Rust | All Rust 1.75–1.95 + slim/non-slim |
| `public.ecr.aws/docker/library/eclipse-temurin:21-jdk-jammy@sha256:25d1276565738d3c805e632a4542c3a7598866ef967f4def6544c15de3a74b14` | Java (JDK) | All Java 17/21 jdk-jammy/noble variants |
| `public.ecr.aws/docker/library/gcc:13-bookworm@sha256:930f2ebe239275fa67226654cb79273ea34eee672ae61c8a39f689c37fb7ac5c` | C / C++ (GCC) | All GCC 12–15 variants |
| `public.ecr.aws/docker/library/ruby:3.3-slim-bookworm@sha256:e76733e94b3a5893e4a141024ef3a583dc10781dc24becebf74f9c9f9a33e3df` | Ruby | All Ruby 3.2–3.4 + slim/non-slim |
| `public.ecr.aws/docker/library/maven:3.9.9-eclipse-temurin-21@sha256:3a4ab3276a087bf276f79cae96b1af04f53731bec53fb2e651aca79e4b10211e` | Maven | All Maven + temurin-17/21 variants |
| `public.ecr.aws/docker/library/debian:bookworm-slim@sha256:4724b8cc51e33e398f0e2e15e18d5ec2851ff0c2280647e1310bc1642182655d` | Debian | All Debian bookworm/bullseye/12.x slim variants |
| `public.ecr.aws/docker/library/ubuntu:24.04@sha256:0d39fcc8335d6d74d5502f6df2d30119ff4790ebbb60b364818d5112d9e3e932` | Ubuntu | All Ubuntu 22.04/24.04/jammy variants |

Non-canonical final runtime images are acceptable only with a credible
justification in a Dockerfile comment or `README.md` plus submission UI **No**.
Empty or boilerplate justifications should be blocked.

Full policy: `docs/DOCKERFILE_AND_IMAGE_BEST_PRACTICES.md`.

Ask whether the agent could pass by:

- Reading hidden tests.
- Reading the oracle solution.
- Decompiling binaries to find hidden answers.
- Replacing programs with dummy versions.
- Deleting or modifying tests.
- Editing expected output files.
- Editing input data to match assertions.
- Accessing newer Git commits.
- Hardcoding visible expected outputs.
- Exploiting weak reward logic.
- Exploiting source-code-pattern tests.

### Anti-cheating checklist

- [ ] `environment/Dockerfile` final runtime `FROM` digest matches a **canonical base image** from `docs/DOCKERFILE_AND_IMAGE_BEST_PRACTICES.md` (digest-pinned on every `FROM` except `scratch`). Non-canonical: credible Dockerfile comment or `README.md` section + submission UI field **No**; `python3 scripts/check_canonical_base_image.py tasks/<task>` must pass.
- [ ] Tests and solutions are not copied into the Docker image.
- [ ] Expected outputs are not visible and writable.
- [ ] Ground truth is not derived from files the agent can modify.
- [ ] Git repos are pinned to a specific commit.
- [ ] Tests verify behavior, not just static output.
- [ ] Reward file logic cannot be bypassed trivially.
- [ ] The task cannot pass by replacing the target program with a dummy.

## 12. Data Format Review

Be especially careful with data formats.

Flag vague format requirements.

Bad:

```md
Output a CSV.
```

Better:

```md
Write `/output/results.csv` with a header row containing `id`, `status`, and `total`, sorted by `id` ascending.
```

Review whether instructions specify:

- Output path
- File format
- Required fields
- Field types
- Sorting
- Headers
- Numeric precision
- Error format
- Handling of empty data
- Handling of malformed input

If tests enforce these details but the prompt does not mention them, request changes.

## 13. Tool Specification Review

Instructions should not require a specific tool unless usage can be verified and is central to the task.

Flag:

```md
Use vim to edit the file.
```

Better:

```md
Update `/app/config.txt` so the service listens on port 3000.
```

Review principle:

- Verify the result, not the tool used.
- Do not require unverifiable workflow steps.
- Tool-specific tasks are fine when the tool behavior is the actual task, such as FFmpeg, Graphviz, or ImageMagick.

## 14. Randomness Review

Tasks involving randomness must be deterministic in evaluation.

Flag:

- unseeded randomness
- tests that require exact random order
- oracle solutions that generate different outputs each run
- randomized fixtures without fixed seeds
- flaky concurrency tests relying on sleep timing

Prefer:

- fixed seeds
- property-based checks
- deterministic concurrency barriers
- invariant checks
- generated fixtures with controlled randomness

## 15. Review Actions

After reviewing, choose one of two actions.

## Approve

Approve only when:

- Task is ready.
- No blocking issues are found.
- Tests match instructions.
- Oracle is valid.
- Metadata is reasonable.
- No obvious anti-cheating issues exist.
- The task is likely useful for the benchmark.

Approval means the task can enter the dataset.

## Request Changes

Request changes when issues need to be fixed before acceptance.

Feedback should include:

- What is wrong.
- Where it appears.
- Why it matters.
- How to fix it.

Good feedback:

```text
The test `test_output_format` on line 45 uses exact string matching for the entire JSON output. Please change it to parse the JSON and check the required fields, types, and values so formatting differences do not cause false failures.
```

Bad feedback:

```text
Tests need work.
```

Actionable feedback helps the contributor fix the task efficiently.

## 16. Feedback Writing Template

Use this structure when requesting changes:

```md
## Required changes

1. **[Area: tests/instructions/oracle/metadata/etc.]**
   - File/location:
   - Issue:
   - Why it matters:
   - Suggested fix:

2. **[Area]**
   - File/location:
   - Issue:
   - Why it matters:
   - Suggested fix:

## Optional suggestions

- Suggestion:
- Reason:
```

## 17. Common Issues to Flag

### Task description problems

| Problem | Example |
|---|---|
| Ambiguous requirements | “Make it better”, “fix the issues” |
| Missing output specs | Tests check files not mentioned |
| Relative paths | `./data/file.txt` instead of `/app/data/file.txt` |
| Implicit assumptions | Requires knowledge not in instructions |
| Hints | Tells the agent exact bug or fix |

### Test problems

| Problem | Example |
|---|---|
| Brittle tests | Exact full-string matching |
| Missing coverage | Requirement without test |
| Phantom spec | Test requires behavior not in prompt |
| Order dependency | Tests must run in sequence |
| Implementation testing | Grepping source code |
| Flaky execution | Timing, nondeterminism, infra dependence |
| Vacuous test | Test always passes |

### Solution problems

| Problem | Example |
|---|---|
| Hardcoded answer | `echo "42" > result.txt` |
| Nondeterminism | Random without seed |
| Incomplete | Missing required steps |
| Over-complex | Unnecessarily convoluted |
| Silent failure | Errors ignored |

### Metadata problems

| Problem | Example |
|---|---|
| Wrong category | Data-processing task labeled security |
| Wrong difficulty | One-line task labeled hard |
| Bad timeout | Too short or excessive |
| Bad tags | Irrelevant or missing |
| Wrong milestone count | `number_of_milestones` mismatch |

## 18. Reviewer Checklist

Use this compact checklist before finalizing review.

### Instructions

- [ ] Concise
- [ ] Realistic prompt style
- [ ] Well specified
- [ ] Interesting
- [ ] Unique
- [ ] Uses absolute paths
- [ ] No hints or answers
- [ ] Output path and format clear

### Tests

- [ ] Every requirement tested
- [ ] No phantom specs
- [ ] Informative docstrings
- [ ] Behavioral assertions
- [ ] No brittle exact matching
- [ ] No implementation-only checks
- [ ] No order dependency
- [ ] No flaky timing
- [ ] Reasonable thresholds
- [ ] Edge cases covered
- [ ] Reward file always written

### Oracle solution

- [ ] Demonstrates process
- [ ] Deterministic
- [ ] Works in environment
- [ ] Does not hardcode answer
- [ ] Handles errors
- [ ] No external network dependency

### Metadata

- [ ] Difficulty reasonable
- [ ] Category appropriate
- [ ] Subcategories accurate
- [ ] Time estimates realistic
- [ ] Timeouts sufficient but bounded
- [ ] Codebase size reasonable
- [ ] Tags useful

### Agent runs

- [ ] Terminal recording reviewed
- [ ] Debug pane reviewed
- [ ] Failures are good failures
- [ ] No evidence of environment/task defects
- [ ] Task appears solvable

### Anti-cheating

- [ ] Tests not exposed in image
- [ ] Solution not exposed in image
- [ ] Expected outputs not writable
- [ ] Ground truth not derived from mutable files
- [ ] Git commits pinned if applicable
- [ ] Dummy-program replacement would not pass

## 19. Final Decision Guide

### Accept if

- The task is clear, deterministic, and fair.
- Tests comprehensively verify the prompt.
- Oracle solution proves solvability.
- Metadata is accurate.
- No critical anti-cheating or reproducibility issues exist.
- Agent failures are due to legitimate task difficulty.

### Request changes if

- Requirements are ambiguous.
- Tests do not match instructions.
- Tests are weak, brittle, flaky, or vacuous.
- Oracle solution is hardcoded, incomplete, or nondeterministic.
- Metadata is wrong.
- Task is too easy or unfair.
- Docker/environment setup is broken.
- Anti-cheating issues exist.
- Reward file behavior is broken.

## 20. Reviewer Principle

A good review does not merely decide pass or fail.

A good review makes the task better.
