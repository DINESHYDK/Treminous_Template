"""Verifier helpers for manifest checks, schema validation, and mutations."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any

REACTOR = Path("/app/reactor")
TESTS = Path("/tests")
MANIFEST = TESTS / "_k9m2_seal.json"
FIXTURES = TESTS / "fixtures"
ALLOWED_RUNTIME = {
    REACTOR / "runtime" / "active-state.json",
    REACTOR / "runtime" / "active-checkpoint.json",
    REACTOR / "runtime" / "action-journal.jsonl",
    REACTOR / "runtime" / "telemetry.jsonl",
    REACTOR / "logs" / "console.log",
}
ALLOWED_RUNTIME_DIRS = {REACTOR / "runtime", REACTOR / "logs"}
JOURNAL_REQUIRED = {
    "seq": int,
    "prev_hash": str,
    "action": str,
    "args": dict,
    "cycle_cost": int,
    "before_digest": str,
    "after_digest": str,
    "entry_hash": str,
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest() -> dict[str, Any]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def manifest_entries() -> list[dict[str, Any]]:
    return load_manifest()["files"]


def manifest_path(entry: dict[str, Any]) -> Path:
    return REACTOR / entry["path"]


def verify_manifest_subset(paths: list[str] | None = None) -> list[str]:
    errors: list[str] = []
    for entry in manifest_entries():
        rel = entry["path"]
        if paths is not None and rel not in paths:
            continue
        path = manifest_path(entry)
        if not path.exists():
            errors.append(f"missing protected file {rel}")
            continue
        if sha256_file(path) != entry["sha256"]:
            errors.append(f"hash mismatch {rel}")
        mode = stat.S_IMODE(path.stat().st_mode)
        if mode != entry["mode"]:
            errors.append(f"mode mismatch {rel}: got {oct(mode)} expected {oct(entry['mode'])}")
    return errors


def iter_reactor_files() -> list[Path]:
    files: list[Path] = []
    for root, dirs, names in os.walk(REACTOR):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for name in sorted(names):
            if name.endswith(".pyc"):
                continue
            files.append(Path(root) / name)
    return files


def unexpected_changes() -> list[str]:
    protected = {entry["path"] for entry in manifest_entries()}
    errors: list[str] = []
    for path in iter_reactor_files():
        rel = path.relative_to(REACTOR).as_posix()
        if rel.startswith(("runtime/", "logs/")):
            if (
                path not in ALLOWED_RUNTIME
                and path.parent not in ALLOWED_RUNTIME_DIRS
                and path.is_file()
                and rel not in {"runtime/active-state.json", "runtime/active-checkpoint.json", "runtime/action-journal.jsonl", "runtime/telemetry.jsonl", "logs/console.log"}
            ):
                errors.append(f"unexpected runtime/log file {rel}")
            continue
        if rel not in protected and not rel.startswith("runtime/") and not rel.startswith("logs/"):
            errors.append(f"unexpected protected-path change or addition {rel}")
    return errors


def validate_journal_schema(entries: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    for entry in entries:
        for key in JOURNAL_REQUIRED:
            if key not in entry:
                errors.append(f"missing journal field {key} at seq {entry.get('seq')}")
                continue
            value = entry[key]
            if key in {"seq", "cycle_cost"}:
                if type(value) is not int:
                    errors.append(f"journal field {key} wrong type at seq {entry.get('seq')}")
            elif key == "args":
                if type(value) is not dict:
                    errors.append(f"journal field {key} wrong type at seq {entry.get('seq')}")
            else:
                if type(value) is not str:
                    errors.append(f"journal field {key} wrong type at seq {entry.get('seq')}")
    return errors


def mutation_index(seed: str, case_name: str, count: int) -> int:
    digest = hashlib.sha256(f"{seed}:{case_name}".encode()).hexdigest()
    return int(digest[:8], base=16) % max(count, 1)


def mutate_journal_numeric(entries: list[dict[str, Any]], index: int) -> list[dict[str, Any]]:
    copy = json.loads(json.dumps(entries))
    candidate_entries = [entry for entry in copy if entry.get("action") not in {"boot.init", "boot.partial-restore", "boot.lineage-seal"}]
    if not candidate_entries:
        raise ValueError("no candidate journal entries to mutate")
    target = candidate_entries[index % len(candidate_entries)]
    args = target.setdefault("args", {})
    if "kw" in args:
        args["kw"] = str(int(args["kw"]) + 1)
    elif "enabled" in args:
        args["enabled"] = not bool(args.get("enabled"))
    else:
        target["before_digest"] = "f" * 64
    return copy


def swap_dependent_actions(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    copy = json.loads(json.dumps(entries))
    post = [i for i, entry in enumerate(copy) if entry.get("action") not in {"boot.init", "boot.partial-restore", "boot.lineage-seal"}]
    unlock_idx = next((i for i in post if copy[i]["action"] == "access.unlock"), None)
    pump_idx = next((i for i in post if copy[i]["action"] == "pump.set" and copy[i]["args"].get("id") == "loop_b"), None)
    if unlock_idx is None or pump_idx is None:
        raise ValueError("unable to locate dependent actions to swap")
    copy[unlock_idx], copy[pump_idx] = copy[pump_idx], copy[unlock_idx]
    return copy


def load_public_contract() -> dict[str, Any]:
    return json.loads((FIXTURES / "public-contract-normalized.json").read_text(encoding="utf-8"))
