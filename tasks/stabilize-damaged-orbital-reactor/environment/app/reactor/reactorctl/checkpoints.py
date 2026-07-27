from __future__ import annotations

import json
from typing import Any

from reactorctl.errors import ReactorError
from reactorctl.journal import load_entries, verify_chain
from reactorctl.state import (
    checkpoint_path,
    load_json,
    save_json,
    seed_dir,
    state_digest,
)


def load_checkpoint() -> dict[str, Any]:
    return load_json(checkpoint_path())


def load_legacy() -> dict[str, Any]:
    return load_json(seed_dir() / "legacy-checkpoint.json")


def verify() -> dict[str, Any]:
    head = verify_chain()
    active = load_checkpoint()
    legacy = load_legacy()
    entries = load_entries()
    trusted_head = legacy.get("trusted_journal_head_hash")
    if not entries:
        trusted_head = legacy.get("seed_head_hash", trusted_head)
    else:
        trusted_head = entries[-1]["entry_hash"] if entries else legacy.get("seed_head_hash")
    ok = active.get("journal_head_hash") == head
    if active.get("journal_head_hash") != head:
        raise ReactorError(
            "active checkpoint journal head {} does not match journal tail {}".format(
                active.get("journal_head_hash"), head
            )
        )
    return {"ok": ok, "head_hash": head, "checkpoint_seq": active.get("seq")}


def recover(state: dict[str, Any]) -> dict[str, Any]:
    head = verify_chain()
    legacy = load_legacy()
    base = load_json(seed_dir() / "base-state.json")
    recovered = json.loads(json.dumps(base))
    recovered["checkpoint_recovered"] = True
    recovered["mode"] = "RECOVERING"
    checkpoint = {
        "seq": legacy.get("trusted_seq", 6),
        "parent_hash": legacy.get("parent_hash"),
        "schema_version": 2,
        "journal_head_hash": head,
        "state_digest": state_digest(recovered),
        "lineage": "recovered-from-trusted-prefix",
    }
    save_json(checkpoint_path(), checkpoint)
    return recovered


def refresh(state: dict[str, Any], head_hash: str) -> None:
    active = load_checkpoint()
    active["journal_head_hash"] = head_hash
    active["state_digest"] = state_digest(state)
    save_json(checkpoint_path(), active)
