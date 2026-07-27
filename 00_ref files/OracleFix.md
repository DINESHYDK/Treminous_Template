# Oracle / Terminus Environment Boot Fix

Reference for Project Terminus (Terminal-Bench 3) tasks that show:

> **This task is not tested with any agents as the Oracle solution failed. Please fix the Oracle solution and re-run the tests.**

when the real failure is **environment startup**, not a broken `solution/solve.sh`.

---

## Symptom

- Terminus / difficulty-check UI reports **oracle failed** and skips agent evaluation.
- Difficulty-check artifact (`difficulty_check_artifact_*.zip`) shows:
  - `EnvironmentStartTimeoutError: Environment start timed out after 600.0 seconds`
  - Failure in Daytona `ensure_dirs(mount_targets)` during `_start_agent_environment`
  - `agent_result: null`, `verifier_result: null` — oracle and pytest **never ran**
- **Local Harbor passes**: `python3 scripts/harbor_gate.py tasks/<task> --oracle --nop` → oracle `1.0`, NOP `0.0`

Do **not** confuse this with:

| Failure type | Where it shows up | Fix |
|--------------|-------------------|-----|
| **Boot timeout** (this doc) | `exception.txt` → `EnvironmentStartTimeoutError` | Dockerfile / harness boot |
| Missing pip dep | `test-stdout.txt` → `ModuleNotFoundError` | `environment/requirements.txt` |
| Permission denied | `test-stdout.txt` → `PermissionError` on `/app/...` | `chown` or run as root |
| Real oracle bug | `test-stdout.txt` → pytest assertion failures | `solution/solve.sh` / source fix |

---

## Root cause (confirmed 2026-07-15)

On **Daytona** (Terminus cloud), containers with:

```dockerfile
USER agent          # non-root uid 1000
```

often **never finish environment startup** within the 600s Harbor limit. Harbor cannot complete writable mount setup (`/logs`, `/tests`, `/solution`).

Tasks that **work on Terminus** (api-credential-exposure-audit, redis-jwt-rotation-incident) run as **root** — no `USER agent`, no blocking `ENTRYPOINT`.

### Pattern across tasks

| Task | `USER agent` | `ENTRYPOINT` | Terminus result (before fix) |
|------|--------------|--------------|------------------------------|
| api-credential-exposure-audit | No | No | Works |
| redis-jwt-rotation-incident | No | Yes → **removed** | Works (hardened boot pattern) |
| vendor-lock-release-verifier | Yes → **fixed** | No | Failed → **works after fix** |
| recover-bind-dnssec-… | Yes → **fixed** | No | Failed |
| lockseal-redis-deps-verify | Yes → **fixed** | Yes → **removed** | Failed |

---

## Solution (boot-only — task semantics unchanged)

### What to change

| File | Change |
|------|--------|
| `environment/Dockerfile` | Remove `useradd`, `chown … agent:agent`, `USER agent` |
| `environment/Dockerfile` | Remove `ENTRYPOINT` if it starts services (Redis, BIND, etc.) |
| `environment/Dockerfile` | Use plain `COPY` instead of `COPY --chown=agent:agent` |
| `environment/Dockerfile` | Keep `CMD ["sleep", "infinity"]` (or app `CMD` like working tasks) |
| `tests/test.sh` | Start/seed services **before pytest** (if entrypoint used to do this) |
| `solution/solve.sh` | Call the same boot script if oracle smoke tests need the service |

### What NOT to change

- `instruction.md` — public contract
- `tests/test_outputs.py` — pass/fail behavior
- Broken source under `environment/` — what agents repair
- Oracle logic (except adding a boot helper call at the top of `solve.sh` if needed)

### Redis / service boot pattern

Match **redis-jwt-rotation-incident**:

1. **Do not** start Redis in `ENTRYPOINT`.
2. **Do** start Redis in `tests/test.sh` before `pytest`.
3. **Do** call the same boot script from `solution/solve.sh` if oracle smoke tests need Redis.
4. Make the boot script **idempotent** (skip start if `redis-cli PING` already returns `PONG`).

---

## Minimal Dockerfile diff (vendor-lock / recover-bind)

**Before:**

```dockerfile
    && useradd -m -u 1000 agent \
    && mkdir -p /logs/verifier /logs/agent \
    && chown -R agent:agent /app ... /logs

USER agent

CMD ["sleep", "infinity"]
```

**After:**

```dockerfile
    && mkdir -p /logs/verifier /logs/agent

CMD ["sleep", "infinity"]
```

---

## lockseal-redis-deps-verify (extra step)

This task also had `ENTRYPOINT ["/app/entrypoint.sh"]` starting Redis at container boot.

1. Remove `ENTRYPOINT` and `USER agent` from Dockerfile.
2. Turn `entrypoint.sh` into a **boot helper** (no `exec "$@"`).
3. Call `bash /app/entrypoint.sh` from `tests/test.sh` before pytest.
4. Call `bash /app/entrypoint.sh` at the top of `solution/solve.sh` for oracle smoke tests.

---

## Verification checklist

After applying the fix:

```bash
# 1. Local oracle + NOP
python3 scripts/harbor_gate.py tasks/<task> --oracle --nop

# 2. Confirm diff scope (boot files only)
git diff --stat tasks/<task>/

# 3. Repackage
python3 scripts/package_task.py tasks/<task> \
  --out Task_Ready_To_Submit/<task>.zip --validate

# 4. Upload to Terminus and confirm difficulty check passes oracle stage
```

**Acceptance:**

- Local oracle `1.0`, NOP `0.0`
- `instruction.md` unchanged
- Terminus no longer shows `EnvironmentStartTimeoutError`
- Agent evaluation runs (oracle gate cleared)

---

## Diagnose from difficulty-check zip

```bash
unzip -p difficulty_check_artifact_<task>.zip \
  'jobs/github-action-oracle_tbench-task_1/tbench-task__*/exception.txt' | head -20
```

- `EnvironmentStartTimeoutError` → this doc (boot fix)
- `ModuleNotFoundError` in verifier logs → fix `requirements.txt`
- pytest `FAILED` with assertion → real oracle / solution bug

---

## Evidence

- **Confirmed fix:** `vendor-lock-release-verifier` — removing `USER agent` from Dockerfile; Terminus difficulty check proceeded past oracle stage (2026-07-15).
- **Local control:** All five tasks pass `harbor_gate.py --oracle --nop` on Docker after boot alignment.

---

## Prevention for new tasks

When authoring `environment/Dockerfile`:

1. **Do not use `USER agent`** unless Terminus explicitly requires it and you have confirmed Daytona startup.
2. **Do not use `ENTRYPOINT`** to start Redis, BIND, or HTTP services — start them in `tests/test.sh` (and `solve.sh` if needed).
3. Compare against working tasks: `tasks/api-credential-exposure-audit`, `tasks/redis-jwt-rotation-incident`.
4. Run local Harbor gates **and** Terminus difficulty check before assuming oracle is broken.
