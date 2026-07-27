from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from reactorctl.canonical_json import canonical_dumps
from reactorctl.paths import config_dir, runtime_dir, seed_dir


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def state_digest(state: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_dumps(state).encode("utf-8")).hexdigest()


def load_mission() -> dict[str, Any]:
    return load_json(config_dir() / "mission.json")


def active_state_path() -> Path:
    return runtime_dir() / "active-state.json"


def load_state() -> dict[str, Any]:
    return load_json(active_state_path())


def save_state(state: dict[str, Any]) -> None:
    save_json(active_state_path(), state)


def clone_state(state: dict[str, Any]) -> dict[str, Any]:
    return deepcopy(state)


def seed_prefix_path() -> Path:
    return seed_dir() / "journal-prefix.jsonl"


def journal_path() -> Path:
    return runtime_dir() / "action-journal.jsonl"


def checkpoint_path() -> Path:
    return runtime_dir() / "active-checkpoint.json"
