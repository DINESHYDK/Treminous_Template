# Checkpoint Recovery

Verify the active checkpoint against the journal tail with `checkpoint verify`.
When lineage is stale after a partial restore, run `checkpoint recover` (journal action `checkpoint.recover`) to re-anchor state to the trusted journal prefix head before other recovery actions.
Unlock sectors with `access unlock` (journal action `access.unlock`) after deriving the recovery token.
Coolant and valve changes append journal actions such as `pump.set`.
Each journal line is canonical JSON linked by **sha256** digests (`entry_hash`, `prev_hash`, `before_digest`, `after_digest`) of length **64** hex characters (parsed with hex base **16**).
The trusted seed prefix begins with boot records `boot.init`, `boot.partial-restore`, and `boot.lineage-seal` before operator actions append.
