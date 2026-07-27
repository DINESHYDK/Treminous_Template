from __future__ import annotations

import hashlib
from typing import Any

from reactorctl.canonical_json import canonical_dumps
from reactorctl.errors import ReactorError
from reactorctl.state import journal_path, seed_prefix_path, state_digest


GENESIS = "0" * 64


def read_lines(path) -> list[str]:
    if not path.exists():
        return []
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_entries() -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for line in read_lines(journal_path()):
        entries.append(__import__("json").loads(line))
    return entries


def prefix_byte_length() -> int:
    text = seed_prefix_path().read_text(encoding="utf-8")
    return len(text.encode("utf-8")) if text else 0


def verify_prefix_preserved() -> None:
    runtime = journal_path().read_bytes()
    prefix = seed_prefix_path().read_bytes()
    if not runtime.startswith(prefix):
        raise ReactorError("journal seed prefix was modified")


def entry_hash(entry: dict[str, Any]) -> str:
    payload = {k: v for k, v in entry.items() if k != "entry_hash"}
    return hashlib.sha256(canonical_dumps(payload).encode("utf-8")).hexdigest()


def verify_chain(entries: list[dict[str, Any]] | None = None) -> str:
    verify_prefix_preserved()
    entries = entries if entries is not None else load_entries()
    prev = GENESIS
    for entry in entries:
        if entry.get("prev_hash") != prev:
            raise ReactorError("journal hash chain broken at seq {}".format(entry.get("seq")))
        expected = entry_hash(entry)
        if entry.get("entry_hash") != expected:
            raise ReactorError("journal entry hash mismatch at seq {}".format(entry.get("seq")))
        prev = expected
    return prev


def append_entry(action: str, args: dict[str, Any], cycle_cost: int, before: dict, after: dict) -> dict[str, Any]:
    verify_prefix_preserved()
    entries = load_entries()
    seq = len(entries) + 1
    prev = GENESIS if not entries else entries[-1]["entry_hash"]
    entry = {
        "seq": seq,
        "prev_hash": prev,
        "action": action,
        "args": args,
        "cycle_cost": cycle_cost,
        "before_digest": state_digest(before),
        "after_digest": state_digest(after),
    }
    entry["entry_hash"] = entry_hash(entry)
    with journal_path().open("a", encoding="utf-8") as handle:
        handle.write(canonical_dumps(entry) + "\n")
    return entry
