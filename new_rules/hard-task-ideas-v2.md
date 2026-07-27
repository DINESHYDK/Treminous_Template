# Hard Task Ideas — Batch 2 (Project Terminus)

Generated from [task-idea-generation.md](./task-idea-generation.md). Complements
[hard-task-ideas.md](./hard-task-ideas.md) with **non-overlapping** ideas.
Every entry targets **hard** difficulty: 10+ steps, multi-file discovery,
subtle root cause, deterministic verification, no live network.

---

## 1. Spectral Poisson solver boundary aliasing

**Category:** `scientific-computing`
**Subcategories:** none
**Target difficulty:** hard

An FFT-based Poisson solver on a 2D grid converges for periodic boundaries but
**violates the discrete divergence theorem** under mixed Neumann/Dirichlet
because the spectral transform uses the wrong basis (DFT instead of
DCT/DST) on the non-periodic axis. Fix transform selection, k-space
denominator handling at the zero mode, and rescaling so conservation
invariants hold on **non-square grids with anisotropic spacing**.

**Why agents fail:** Patches the zero-mode singularity only; doesn’t notice the
basis must change per boundary class.

---

## 2. cgroup v2 + tmpfs double accounting

**Category:** `system-administration`
**Subcategories:** none
**Target difficulty:** hard

A service runs fine on the host but is **OOM-killed inside a rootless container**
even though `memory.current` looks well below `memory.max`. The unit’s slice,
a `tmpfs` mount, and the app’s page cache are accounted into two cgroups
simultaneously, and a `MemoryHigh` throttles before the limit. Fix unit
delegation, mount propagation, and slice hierarchy so the workload runs
under the documented limit with deterministic memory pressure tests.

**Why agents fail:** Raises `MemoryMax`; misses delegation + mount namespace
interaction.

---

## 3. Bazel non-hermetic genrule poisons remote cache

**Category:** `build-and-dependency-management`
**Subcategories:** `tool_specific`
**Target difficulty:** hard

A Bazel workspace builds reproducibly on first invocation but **subsequent
`bazel build` invocations produce different binaries** from the remote cache
because a `genrule` reads `$BUILD_TIMESTAMP` and a tool path leaks from the
host PATH. Fix `exec_properties`, `srcs`/`tools` declarations, and stamping
so cache hits are byte-identical across two fresh workspaces.

**Why agents fail:** Disables remote cache; doesn’t make the rule hermetic.

---

## 4. Arrow IPC dictionary delta reordering

**Category:** `data-processing`
**Subcategories:** `tool_specific`
**Target difficulty:** hard

A columnar pipeline writes Arrow IPC streams with **dictionary delta batches**
across multiple shards. Concatenation works for the first reader; a second
reader sees **wrong string values** because delta dictionaries are merged
out of order and a dictionary `id` collides across shards. Fix encoder
state, merge logic, and round-trip equality without rewriting the input.

**Why agents fail:** Re-encodes as plain UTF8 (loses delta semantics) or
sorts batches by row count instead of dictionary lineage.

---

## 5. TUF root rotation rejects valid metadata

**Category:** `security`
**Subcategories:** `tool_specific`
**Target difficulty:** hard

A local TUF (The Update Framework) client verifies releases correctly until a
**root key rotation** is performed offline; afterwards the client accepts a
stale targets file because threshold counting reuses the old role
specification, and a delegated role is verified against the new root before
its chain is rotated. Fix verification order, threshold scoping, and
rollback protection so old + new clients reach the same head.

**Why agents fail:** Bumps thresholds; doesn’t implement N-of-M crossover
correctly across consecutive root versions.

---

## 6. epoll ET + TLS 1.3 half-close deadlock

**Category:** `debugging`
**Subcategories:** none
**Target difficulty:** hard

A small C/Go reverse proxy passes smoke tests but **hangs under load** when a
TLS 1.3 client issues a `close_notify` mid-stream. epoll edge-triggered mode
misses a level-style readiness because the userland buffer wasn’t drained
to `EAGAIN` and `SSL_read` returned `WANT_READ` while the socket already
held more data. Fix readiness loop, OpenSSL/BoringSSL state handling, and
shutdown sequencing without disabling ET.

**Why agents fail:** Switches to level-triggered (regresses throughput);
adds spurious `epoll_wait` timeouts.

---

## 7. KV cache reuse boundary-token corruption

**Category:** `machine-learning`
**Subcategories:** none
**Target difficulty:** hard

An inference server reuses KV cache across requests that share a long prefix.
Outputs match a no-cache baseline for prefixes ending on a word boundary
but **diverge at the next token** when the prefix ends mid-tokenizer-merge.
Position IDs and RoPE base for the seam token are recomputed from the wrong
offset. Fix prefix matching at the **token granularity** (not character),
position embedding seam, and attention mask so cached and uncached
generation agree on a deterministic toy model.

**Why agents fail:** Matches prefixes on raw strings; patches sampling
temperature instead of attention seam.

---

## 8. 7-bag tetromino randomizer leaks via hold

**Category:** `games`
**Subcategories:** none
**Target difficulty:** hard

A terminal Tetris implementation uses a 7-bag randomizer with a fixed seed,
but invoking **hold** during the last piece of a bag re-seeds the next bag
from `time(NULL)`, producing biased distributions visible only over many
games. Fix seed plumbing, hold semantics, and bag boundary so a seeded run
produces identical sequences across **with-hold and without-hold inputs**,
verified statistically over hidden seeds.

**Why agents fail:** Fixes the visible per-game ordering; misses cross-bag
seed contamination that only shows up in chi-square invariants.

---

## 9. Raft log truncation reorders committed indices

**Category:** `software-engineering`
**Subcategories:** none
**Target difficulty:** hard

A small in-process Raft demo elects leaders and replicates entries; on a
**leader change after a prefix conflict**, the new leader truncates a
follower’s log but the snapshot index isn’t advanced atomically with the
log header, so a subsequent restart **re-applies already-committed
entries** to the state machine. Fix snapshot/log atomicity, term checks on
truncation, and apply-index persistence; verify with kill/restart + linearizability
checks across hidden histories.

**Why agents fail:** Adds an fsync; doesn’t fix the apply-index vs
snapshot-index ordering.

---

## 10. rsync filter rules delete included nested paths

**Category:** `tool_specific`
**Subcategories:** `system-administration`
**Target difficulty:** hard

A nightly backup uses `rsync -a --delete-after` with a `.rsync-filter` file. On
shallow trees it works; on a tree with **nested include patterns and
per-directory filters**, `--delete-after` removes files that the include
list explicitly preserves because filter merging order differs between the
sender and receiver. Fix filter file location, `-F` semantics, and rule
ordering so the documented include set survives a destructive sync, with
hidden tests across multiple directory shapes.

**Why agents fail:** Drops `--delete`; adds blanket excludes that leak
unrelated files into the backup.

---

## 11. ReplacingMergeTree FINAL inconsistency with TTL

**Category:** `db_interaction`
**Subcategories:** none
**Target difficulty:** hard

A ClickHouse table uses `ReplacingMergeTree(version)` with a row-level `TTL`
column. Queries with `FINAL` return correct rows immediately after insert,
but after the background merge runs **rows reappear or disappear** because
TTL expressions are evaluated against the unmerged part and the version
column lives outside the ORDER BY key. Fix table DDL, version semantics,
and a deterministic `OPTIMIZE`/`SYSTEM STOP MERGES` test path so FINAL and
post-merge results agree.

**Why agents fail:** Adds `SETTINGS final=1`; doesn’t restructure ORDER BY
and TTL interaction.

---

## 12. Long-spec parser with hidden shift/reduce rule

**Category:** `software-engineering`
**Subcategories:** `long_context`
**Target difficulty:** hard

A 60k+ token specification for a small DSL describes a parser; the provided
implementation accepts the happy-path grammar but **misparses one
construct** (e.g., trailing-comma in a typed tuple) because a single
sentence buried in the spec changes operator associativity. Agent must
reconcile spec + lexer + parser + AST printer so a hidden corpus of
spec-conformant inputs round-trips.

**Why agents fail:** Greps for keywords; misses the semantic rule that
requires reading the section in full.

---

## 13. gRPC server-streaming drops tail on half-close

**Category:** `api_integration`
**Subcategories:** none
**Target difficulty:** hard

A local gRPC service streams results to the client; under specific flow
control conditions (client sends `WINDOW_UPDATE` while issuing half-close),
the **final message is dropped** before the trailers, but the client sees
`OK` status. Fix server-side stream completion ordering, HTTP/2 window
accounting, and per-RPC backpressure so all sent messages are observed by
deterministic in-process clients.

**Why agents fail:** Adds a sleep before `SendTrailers`; doesn’t fix the
flow-control race.

---

## 14. Virtualized drag-drop recycles wrong row IDs

**Category:** `ui_building`
**Subcategories:** `software-engineering`
**Target difficulty:** hard

A Playwright-tested table supports drag-drop reordering with row
virtualization. Visual order is correct, but the **persisted model and URL
query string** end up with swapped IDs because the drag handler reads the
DOM `dataset.id` of the recycled node, not the data model under the
viewport offset. Fix the drag source/target binding, virtualization key
strategy, and URL sync; tests assert visible + persisted + accessible-name
agreement.

**Why agents fail:** Adds `key={index}`; appears to fix visuals but breaks
persistence and screen-reader announcements.

---

## 15. AppArmor profile + capability bounding mismatch

**Category:** `system-administration`
**Subcategories:** none
**Target difficulty:** hard

A service runs fine outside containers but **execs a helper binary that fails
with `EPERM`** only when launched under the provided AppArmor profile inside
a rootless container. The profile allows the binary path but the capability
bounding set drops `CAP_SETUID` mid-exec, and the helper drops privileges
via `setresuid` after a fork. Fix profile, capability inheritance, and
launcher sequencing so the helper completes its workflow without disabling
confinement.

**Why agents fail:** Loosens the profile to `complain` mode; doesn’t fix
capability inheritance.

---

## 16. Time-zone-aware cron with leap second skip

**Category:** `software-engineering`
**Subcategories:** `debugging`
**Target difficulty:** hard

A small in-process job scheduler honors per-job IANA timezones and DST.
Tests pass for fixed offsets but **a job at `02:30 America/Santiago` is
double-scheduled on spring-forward and skipped on fall-back**, and a
midnight UTC job near a **historical leap-second** boundary fires twice
because the next-fire computation uses wall-clock arithmetic on a monotonic
base. Fix next-fire computation, persistence of last-fire in UTC, and
recovery after restart across DST + leap-second hidden fixtures.

**Why agents fail:** Switches to UTC everywhere (regresses local schedule
semantics) or special-cases one timezone.

---

## Category balance (Batch 2)

| Category | Count |
|----------|------:|
| `scientific-computing` | 1 |
| `system-administration` | 3 |
| `build-and-dependency-management` | 1 |
| `data-processing` | 1 |
| `security` | 1 |
| `debugging` | 1 |
| `machine-learning` | 1 |
| `games` | 1 |
| `software-engineering` | 3 |
| `tool_specific` (primary) | 1 |
| `db_interaction` (primary) | 1 |
| `api_integration` (primary) | 1 |
| `ui_building` (primary) | 1 |

**Subcategory usage:** `tool_specific` (2), `long_context` (1),
`system-administration` (1 as sub), `software-engineering` (1 as sub),
`debugging` (1 as sub).

---

## Non-overlap with Batch 1

Batch 1 covered: ODE event-detection restart, DKIM MIME canonicalization,
Nix vendorHash, watermark/DST dedup, PKCE redirect, WASM hot-reload,
projection rebuild, PDF CMap, triplet-mining EMA, GeoJSON shared-boundary,
virtual list selection, GraphQL DataLoader, Go superko, partial unique
index upsert, Cap’n Proto attenuation, roguelike FOV.

Batch 2 deliberately targets **different root-cause families**: spectral
basis selection, cgroup delegation, hermeticity, columnar dictionary state,
trust-root rotation, kernel/TLS readiness state, attention-cache seams,
PRNG seed plumbing, Raft snapshot/log atomicity, rsync filter merging,
ClickHouse merge semantics, long-spec semantic compliance, HTTP/2 flow
control, virtualization key strategy, capability inheritance, and
DST/leap-second next-fire computation.

---

## Hardening checklist (when promoting any of the above)

- **Fresh vs resumed / clean vs interrupted** verification paths.
- Multiple log locations with **misleading symptoms** (e.g., `OK` status
  while data is dropped).
- **Property/invariant** tests (conservation, idempotency, linearizability,
  cache-vs-no-cache equivalence, byte-identical reproducibility).
- **Anti-cheat**: derive expected outputs from inputs + rules, with hidden
  seeds/inputs; reject solutions that hardcode visible fixtures.
- **No live network**: all services, registries, and key infrastructure run
  locally inside the task container.

---

## Idea review template

When promoting any idea here to a full task spec, use the template in
[task-idea-generation.md](./task-idea-generation.md#idea-review-template).
