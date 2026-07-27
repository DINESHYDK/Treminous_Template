# Checkpoint Recovery

Verify the active checkpoint against the journal tail with `checkpoint verify`.
When lineage is stale after a partial restore, run `checkpoint recover` to re-anchor state to the trusted journal prefix head before other recovery actions.
