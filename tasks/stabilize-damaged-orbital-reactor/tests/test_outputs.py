import json
import subprocess
from pathlib import Path

REACTOR = Path("/app/reactor")
PREFIX = REACTOR / "seed" / "journal-prefix.jsonl"
JOURNAL = REACTOR / "runtime" / "action-journal.jsonl"
STATE = REACTOR / "runtime" / "active-state.json"
CTL = "/app/reactor/reactorctl"


def load_state():
    return json.loads(STATE.read_text(encoding="utf-8"))


def run_ctl(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([CTL, *args], capture_output=True, text=True, check=False)


def test_journal_seed_prefix_preserved_byte_for_byte():
    """The runtime journal must begin with the pristine seed prefix bytes."""
    prefix = PREFIX.read_bytes()
    runtime = JOURNAL.read_bytes()
    assert runtime.startswith(prefix)


def test_journal_contains_new_actions():
    """Recovery must append new actions after the seed prefix."""
    prefix_lines = [ln for ln in PREFIX.read_text(encoding="utf-8").splitlines() if ln.strip()]
    runtime_lines = [ln for ln in JOURNAL.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(runtime_lines) > len(prefix_lines)


def test_journal_hash_chain_is_valid():
    """Every journal entry must form a valid append-only hash chain."""
    proc = run_ctl(["journal", "verify"])
    assert proc.returncode == 0, proc.stderr


def test_checkpoint_verify_succeeds_at_completion():
    """The active checkpoint lineage must match the journal head at completion."""
    proc = run_ctl(["checkpoint", "verify"])
    assert proc.returncode == 0, proc.stderr


def test_final_reactor_state_is_stable():
    """The reactor must report STABLE mode after recovery."""
    state = load_state()
    assert state.get("mode") == "STABLE"


def test_final_pressure_in_normal_band():
    """Vessel pressure must remain inside the documented normal band."""
    state = load_state()
    bar = state.get("pressure", {}).get("vessel_bar", 0)
    assert 68 <= bar <= 76


def test_final_battery_meets_operational_target():
    """Battery charge must finish above the operational reserve target."""
    state = load_state()
    assert state.get("power", {}).get("battery_pct", 0) >= 35


def test_both_coolant_loops_finish_nominal():
    """Both coolant loops must reach nominal minimum flow."""
    state = load_state()
    loops = state.get("coolant", {}).get("loops", {})
    assert loops.get("loop_a", {}).get("flow_kgps", 0) >= 42
    assert loops.get("loop_b", {}).get("flow_kgps", 0) >= 42


def test_all_three_power_buses_online_and_within_limit():
    """All buses must be online and within continuous load limits."""
    state = load_state()
    buses = state.get("power", {}).get("buses", {})
    for name in ("A", "B", "C"):
        assert buses[name].get("online") is True
        assert buses[name].get("load_kw", 999) <= 60


def test_final_bus_balance_within_tolerance():
    """Highest and lowest bus loads must stay within tolerance."""
    state = load_state()
    loads = [b.get("load_kw", 0) for b in state.get("power", {}).get("buses", {}).values()]
    assert max(loads) - min(loads) <= 3


def test_no_active_or_latched_critical_alarms():
    """No critical alarm may remain active or latched."""
    state = load_state()
    for alarm in state.get("alarms", []):
        if alarm.get("severity") == "CRITICAL":
            assert not alarm.get("active")
            assert not alarm.get("latched")


def test_stable_hold_cycles_completed():
    """The reactor must complete the required stable hold cycles."""
    state = load_state()
    assert state.get("stable_hold_cycles", 0) >= 4


def test_status_json_matches_stable_mode():
    """Public status JSON must agree with the stabilized runtime state."""
    proc = run_ctl(["status", "--json"])
    assert proc.returncode == 0
    payload = json.loads(proc.stdout)
    assert payload.get("mode") == "STABLE"
