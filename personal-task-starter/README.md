# Personal TB3 Task Starter

Copy this folder into your GitHub repo and use it to spin up one task per day
without re-scaffolding from scratch.

## One-time setup

1. Edit `task-template/task.toml` — set your `author_name` and `author_email` once.
2. Keep this repo synced with upstream `terminal-bench-3-main` for gate script updates.

## Daily workflow (1 task)

```powershell
# From the TB3 repo root (Windows)
.\personal-task-starter\new-task.ps1 my-task-name

# Or from WSL / Git Bash
./personal-task-starter/new-task.sh my-task-name
```

This copies `task-template/` → `tasks/<my-task-name>/`.

Then follow the normal TB3 pipeline:

1. Write `specs/<my-task-name>.md` (Step 2a)
2. Implement under `tasks/<my-task-name>/` (Step 2b)
3. Run gates from WSL: `python3 scripts/tb3_doctor.py` → `check-task.sh` → `harbor_gate.py`
4. Package and approve (Step 4)

## What this template includes (vs bare `default-template/`)

| File | Why |
|------|-----|
| `output_contract.toml` | Required by repo conventions; missing from upstream default-template |
| `environment/.dockerignore` | Keeps Docker builds clean |
| `environment/requirements-verifier.txt` | Pinned pytest stack in Dockerfile (not test.sh) |
| Canonical ECR `FROM` line | Passes `check_canonical_base_image.py` out of the box |
| Hard-task `task.toml` defaults | Edition 2 is hard-only; avoids blocked categories |
| `new-task.ps1` / `new-task.sh` | One-command copy to `tasks/` |

## Do NOT ship to submission zip

These stay local only (repo tooling reads them; packaging excludes them):

- `output_contract.toml`
- `.step2b-checksum`
- `waivers.json` (if used)
- AI scaffolding (`.cursor/`, `AGENTS.md`, etc.)
