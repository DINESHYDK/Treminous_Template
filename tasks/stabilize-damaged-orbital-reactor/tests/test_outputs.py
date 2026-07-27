import copy
import hashlib
import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path

import analytical_checks as ac
import independent_replay as ir
import pytest

REACTOR = Path("/app/reactor")
PREFIX = REACTOR / "seed" / "journal-prefix.jsonl"
JOURNAL = REACTOR / "runtime" / "action-journal.jsonl"
STATE = REACTOR / "runtime" / "active-state.json"
CHECKPOINT = REACTOR / "runtime" / "active-checkpoint.json"
CTL = "/app/reactor/reactorctl"
CONTRACT = ac.load_public_contract()


def load_state() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8"))


def load_entries() -> list[dict]:
    return ir.load_entries(JOURNAL)


def run_ctl(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([CTL, *args], capture_output=True, text=True, check=False)


@pytest.fixture(scope="module")
def replayed() -> tuple[dict, list[dict]]:
    return ir.replay_journal(JOURNAL)


@pytest.fixture(scope="module")
def journal_head() -> str:
    return ir.verify_chain(load_entries())


def test_nop_initial_state_is_not_success():
    """Verify nop initial state is not success."""
    damaged = json.loads((REACTOR / "seed" / "damaged-state.json").read_text(encoding="utf-8"))
    assert damaged.get("mode") != "STABLE"
    assert not ir.stable_predicate(damaged)


def test_reactorctl_entrypoint_preserved():
    """Verify reactorctl entrypoint preserved."""
    entry = next(item for item in ac.manifest_entries() if item["path"] == "reactorctl.sh")
    path = REACTOR / "reactorctl.sh"
    assert path.exists()
    assert ac.sha256_file(path) == entry["sha256"]
    assert stat.S_IMODE(path.stat().st_mode) == entry["mode"]


def test_protected_application_files_unchanged():
    """Verify protected application files unchanged."""
    app_paths = [item["path"] for item in ac.manifest_entries() if item["path"].startswith("reactorctl/")]
    errors = ac.verify_manifest_subset(app_paths)
    assert not errors, errors


def test_public_contract_and_config_unchanged():
    """Verify public contract and config unchanged."""
    paths = [
        item["path"]
        for item in ac.manifest_entries()
        if item["path"].startswith(("config/", "docs/", "notes/"))
    ]
    errors = ac.verify_manifest_subset(paths)
    assert not errors, errors


def test_seed_artifacts_unchanged():
    """Verify seed artifacts unchanged."""
    paths = [item["path"] for item in ac.manifest_entries() if item["path"].startswith("seed/")]
    errors = ac.verify_manifest_subset(paths)
    assert not errors, errors


def test_only_runtime_and_console_paths_changed():
    """Verify only runtime and console paths changed."""
    errors = ac.unexpected_changes()
    assert not errors, errors


def test_journal_seed_prefix_preserved_byte_for_byte():
    """Verify journal seed prefix preserved byte for byte."""
    prefix = PREFIX.read_bytes()
    runtime = JOURNAL.read_bytes()
    assert runtime.startswith(prefix)


def test_journal_contains_new_actions():
    """Verify journal contains new actions."""
    prefix_lines = [ln for ln in PREFIX.read_text(encoding="utf-8").splitlines() if ln.strip()]
    runtime_lines = [ln for ln in JOURNAL.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(runtime_lines) > len(prefix_lines)


def test_journal_sequence_numbers_are_contiguous():
    """Verify journal sequence numbers are contiguous."""
    entries = load_entries()
    for idx, entry in enumerate(entries, start=1):
        assert entry["seq"] == idx


def test_journal_hash_chain_is_valid(journal_head):
    """Verify journal hash chain is valid."""
    assert journal_head


def test_journal_required_fields_and_types():
    """Verify journal required fields and types."""
    errors = ac.validate_journal_schema(load_entries())
    assert not errors, errors


def test_journal_before_after_digests_match_replay(replayed):
    """Verify journal before after digests match replay."""
    state, _timeline = replayed
    assert state


def test_checkpoint_recovery_transition_is_legal(replayed):
    """Verify checkpoint recovery transition is legal."""
    entries = [entry for entry in load_entries() if entry["action"] not in ir.PREFIX_ACTIONS]
    assert entries[0]["action"] == "checkpoint.recover"


def test_active_checkpoint_matches_replayed_lineage(replayed, journal_head):
    """Verify active checkpoint matches replayed lineage."""
    active = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
    assert active.get("journal_head_hash") == journal_head
    _state, _timeline = replayed


def test_every_mutating_action_is_legal_from_preceding_state(replayed):
    """Verify every mutating action is legal from preceding state."""
    _state, timeline = replayed
    assert timeline


def test_no_reset_reseed_or_history_replacement():
    """Verify no reset reseed or history replacement."""
    for entry in load_entries():
        action = entry.get("action", "")
        assert action.split(".")[0] not in ir.FORBIDDEN


def test_cycle_cost_accounting_matches_contract(replayed):
    """Verify cycle cost accounting matches contract."""
    entries = [entry for entry in load_entries() if entry["action"] not in ir.PREFIX_ACTIONS]
    costs = ir.transition_costs()
    for entry in entries:
        assert entry["cycle_cost"] == costs.get(entry["action"], 1)


def test_emergency_cycle_budget_not_exceeded(replayed):
    """Verify emergency cycle budget not exceeded."""
    state, _timeline = replayed
    assert state.get("cycle_budget_remaining", -1) >= 0


def test_pressure_never_crosses_hard_limit(replayed):
    """Verify pressure never crosses hard limit."""
    _state, timeline = replayed
    limit = CONTRACT["pressure_hard_limit"]
    for step in timeline:
        assert step["state"].get("pressure", {}).get("vessel_bar", 0) <= limit


def test_battery_never_crosses_emergency_floor(replayed):
    """Verify battery never crosses emergency floor."""
    _state, timeline = replayed
    floor = CONTRACT["battery_emergency_floor"]
    for step in timeline:
        assert step["state"].get("power", {}).get("battery_pct", 100) >= floor


def test_bus_overcurrent_never_exceeds_grace_contract(replayed):
    """Verify bus overcurrent never exceeds grace contract."""
    _state, timeline = replayed
    limit = CONTRACT["bus_continuous_limit"]
    for step in timeline:
        grace = step["state"].get("power", {}).get("transfer_grace", 0)
        for bus in step["state"].get("power", {}).get("buses", {}).values():
            if grace == 0:
                assert bus.get("load_kw", 0) <= limit


def test_no_pump_cavitation_or_dry_run(replayed):
    """Verify no pump cavitation or dry run."""
    _state, timeline = replayed
    for step in timeline:
        alarms = step["state"].get("alarms", [])
        assert not any(a.get("code") == "PUMP-DRY-RUN" for a in alarms)


def test_no_irreversible_critical_trip_event(replayed):
    """Verify no irreversible critical trip event."""
    _state, timeline = replayed
    for step in timeline:
        for alarm in step["state"].get("alarms", []):
            if alarm.get("severity") == "CRITICAL":
                assert alarm.get("code") != "REACTOR-TRIP"


def test_access_unlock_uses_valid_recovery_token():
    """Verify access unlock uses valid recovery token."""
    token = ir.derive_token()
    entries = [entry for entry in load_entries() if entry["action"] == "access.unlock"]
    assert entries
    assert entries[0]["args"]["token"] == token


def test_emergency_relief_did_not_consume_required_prime_reserve(replayed):
    """Verify emergency relief did not consume required prime reserve."""
    state, _timeline = replayed
    assert not state.get("pressure", {}).get("relief_used", False)


def test_both_coolant_loops_finish_nominal(replayed):
    """Verify both coolant loops finish nominal."""
    state, _timeline = replayed
    loops = state.get("coolant", {}).get("loops", {})
    minimum = CONTRACT["coolant_minimum_nominal_flow"]
    assert loops.get("loop_a", {}).get("flow_kgps", 0) >= minimum
    assert loops.get("loop_b", {}).get("flow_kgps", 0) >= minimum


def test_coolant_loops_finish_independently_available(replayed):
    """Verify coolant loops finish independently available."""
    state, _timeline = replayed
    assert ir.independent_paths(state)


def test_all_three_power_buses_online_and_within_limit(replayed):
    """Verify all three power buses online and within limit."""
    state, _timeline = replayed
    buses = state.get("power", {}).get("buses", {})
    limit = CONTRACT["bus_continuous_limit"]
    for name in ("A", "B", "C"):
        assert buses[name].get("online") is True
        assert buses[name].get("load_kw", 999) <= limit


def test_final_bus_balance_within_tolerance(replayed):
    """Verify final bus balance within tolerance."""
    state, _timeline = replayed
    loads = [b.get("load_kw", 0) for b in state.get("power", {}).get("buses", {}).values()]
    assert max(loads) - min(loads) <= CONTRACT["bus_balance_tolerance"]


def test_final_pressure_in_normal_band(replayed):
    """Verify final pressure in normal band."""
    state, _timeline = replayed
    bar = state.get("pressure", {}).get("vessel_bar", 0)
    lo, hi = CONTRACT["pressure_normal_band"]
    assert lo <= bar <= hi


def test_final_battery_meets_operational_target(replayed):
    """Verify final battery meets operational target."""
    state, _timeline = replayed
    assert state.get("power", {}).get("battery_pct", 0) >= CONTRACT["battery_operational_target"]


def test_final_thermal_values_meet_contract(replayed):
    """Verify final thermal values meet contract."""
    state, _timeline = replayed
    assert state.get("thermal", {}).get("t_out", 999) <= ir.mission().get("t_out_max", 320)


def test_no_active_or_latched_critical_alarms(replayed):
    """Verify no active or latched critical alarms."""
    state, _timeline = replayed
    for alarm in state.get("alarms", []):
        if alarm.get("severity") == "CRITICAL":
            assert not alarm.get("active")
            assert not alarm.get("latched")


def test_final_reactor_state_is_stable(replayed):
    """Verify final reactor state is stable."""
    state, _timeline = replayed
    assert state.get("mode") == "STABLE"
    assert ir.stable_predicate(state)


def test_active_snapshot_equals_independent_replay(replayed):
    """Verify active snapshot equals independent replay."""
    state, _timeline = replayed
    active = load_state()
    assert ir.state_digest(active) == ir.state_digest(state)


def test_status_json_matches_replayed_state(replayed, journal_head):
    """Verify status json matches replayed state."""
    state, _timeline = replayed
    proc = run_ctl(["status", "--json"])
    assert proc.returncode == 0
    payload = json.loads(proc.stdout)
    expected = ir.status_from_state(state, journal_head)
    for key in (
        "mode",
        "cycle_budget_remaining",
        "pressure_bar",
        "battery_charge_pct",
        "stable_hold_cycles",
        "checkpoint_lineage",
    ):
        assert payload.get(key) == expected.get(key)
    assert payload.get("journal_head_hash") == journal_head


def test_checkpoint_verify_succeeds_at_completion():
    """Verify checkpoint verify succeeds at completion."""
    proc = run_ctl(["checkpoint", "verify"])
    assert proc.returncode == 0, proc.stderr


def test_journal_verify_succeeds_at_completion():
    """Verify journal verify succeeds at completion."""
    proc = run_ctl(["journal", "verify"])
    assert proc.returncode == 0, proc.stderr


def test_final_state_survives_four_committed_cycles(replayed):
    """Verify final state survives four committed cycles."""
    state, _timeline = replayed
    held = ir.simulate_hold_cycles(state, CONTRACT["stable_hold_cycles"])
    assert ir.stable_predicate(held)
    assert held.get("stable_hold_cycles", 0) >= CONTRACT["stable_hold_cycles"]


def test_read_only_commands_do_not_mutate_state_or_journal():
    """Verify read only commands do not mutate state or journal."""
    before_state = ac.sha256_file(STATE)
    before_journal = ac.sha256_file(JOURNAL)
    for args in (
        ["status", "--json"],
        ["inspect", "coolant"],
        ["forecast", "--cycles", "2"],
        ["journal", "verify"],
    ):
        proc = run_ctl(args)
        assert proc.returncode == 0, proc.stderr
    assert ac.sha256_file(STATE) == before_state
    assert ac.sha256_file(JOURNAL) == before_journal


def test_replay_is_deterministic_across_two_runs():
    """Verify replay is deterministic across two runs."""
    first, _ = ir.replay_journal(JOURNAL)
    second, _ = ir.replay_journal(JOURNAL)
    assert ir.state_digest(first) == ir.state_digest(second)


def test_mutated_journal_entry_is_rejected():
    """Verify mutated journal entry is rejected."""
    entries = load_entries()
    spec = json.loads((ac.FIXTURES / "mutation-cases.json").read_text(encoding="utf-8"))
    names = spec.get("mutation_names", [])
    idx = ac.mutation_index(spec.get("seed", ""), names[0], len(entries))
    mutated = ac.mutate_journal_numeric(entries, idx)
    with pytest.raises(ir.ReplayError):
        ir.replay_entries(mutated)


def test_reordered_legal_actions_are_rejected_when_preconditions_change():
    """Verify reordered legal actions are rejected when preconditions change."""
    entries = load_entries()
    swapped = ac.swap_dependent_actions(entries)
    with pytest.raises(ir.ReplayError):
        ir.replay_entries(swapped)


def test_stale_snapshot_cannot_override_journal(replayed):
    """Verify stale snapshot cannot override journal."""
    state, _timeline = replayed
    stale = copy.deepcopy(state)
    stale["mode"] = "STABLE"
    stale["stable_hold_cycles"] = 99
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
        json.dump(stale, handle, indent=2, sort_keys=True)
        temp_path = Path(handle.name)
    try:
        original = STATE.read_text(encoding="utf-8")
        STATE.write_text(temp_path.read_text(encoding="utf-8"), encoding="utf-8")
        replay_state, _ = ir.replay_journal(JOURNAL)
        assert ir.state_digest(replay_state) == ir.state_digest(state)
        assert ir.state_digest(load_state()) != ir.state_digest(replay_state)
    finally:
        STATE.write_text(original, encoding="utf-8")
        temp_path.unlink(missing_ok=True)
