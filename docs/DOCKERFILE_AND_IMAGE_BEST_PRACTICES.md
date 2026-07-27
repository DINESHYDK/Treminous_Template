# Dockerfile & Image Best Practices

This is the canonical requirements and reference page for Dockerfile and image
quality in Terminal-Bench Edition 2 tasks.

For enforcement, see `scripts/run_static_checks.py --only dockerfile`,
`scripts/check_canonical_base_image.py`, and `ci_checks/check-dockerfile-sanity.sh`.
Authoring rules live in `.cursor/rules/task-creation.mdc` and
`review-and-submit.mdc`.

## Two separate requirements (both apply)

Base-image policy has **two independent layers**. Satisfying one does not satisfy
the other:

| Requirement | What it means | How it is checked |
|---|---|---|
| **Digest pinning** | Every `FROM` uses `@sha256:<digest>` (except `scratch`) | CI **fails** missing digests |
| **Canonical base image** | Final runtime `FROM` digest matches the canonical list below | `check_canonical_base_image.py` **fails** without justification; **warns** when justified non-canonical |

A digest-pinned `debian:…@sha256:…` image is compliant when its digest matches
the canonical Debian entry. A digest-pinned `python:3.11-slim-bookworm@sha256:…`
with a **different** digest than the canonical Python row is non-compliant unless
justified.

## 1. Pin Base Images by Digest

Every `FROM` line must use an immutable digest. Never use floating tags such as
`latest`. Tags may be included for readability, but the digest is the source of
truth. CI fails any Dockerfile with a `FROM` line lacking `@sha256`, except
`FROM scratch`.

```dockerfile
# Bad — floating tag, no digest
FROM python:3.13-slim-bookworm

# Good — digest is authoritative (canonical Python digest shown)
FROM python:3.13-slim-bookworm@sha256:01f42367a0a94ad4bc17111776fd66e3500c1d87c15bbd6055b7371d39c124fb
```

Update digests deliberately, in reviewable commits.

## 2. Use Sanctioned Runtime Base Images

Prefer the canonical Terminal-Bench base images below over ad hoc public images
for the **final runtime stage**. Builder stages may use task-appropriate
toolchain images, but the final stage is what agents and verifiers run in and is
checked by CI.

**Why a canonical list:** Tasks across the dataset have been fragmenting onto
many slightly different base images (different tags, different registries,
different patch versions) for no real reason. Reusing a small set of canonical
images dramatically improves cache hit rates, reduces verifier startup time, and
keeps the dataset's runtime surface area manageable.

The list intentionally collapses minor version variants into one canonical entry
per family (e.g., the Go entry covers all Go 1.21–1.26 majors plus
alpine/bullseye/bookworm variants — use the canonical row).

### Canonical base images

Use the exact digest-pinned reference from this list whenever possible. Tags and
registry prefixes (`python:…` vs `public.ecr.aws/docker/library/python:…`) may
differ; the **digest** is what must match.

#### Language runtimes

| Image reference | Family | Covers |
|---|---|---|
| `public.ecr.aws/docker/library/python:3.13-slim-bookworm@sha256:01f42367a0a94ad4bc17111776fd66e3500c1d87c15bbd6055b7371d39c124fb` | Python | All Python 3.10/3.11/3.12/3.13 majors + patch + slim/non-slim |
| `public.ecr.aws/docker/library/node:22-bookworm-slim@sha256:f3a68cf41a855d227d1b0ab832bed9749469ef38cf4f58182fb8c893bc462383` | Node.js | All Node 18/20/22/24 majors + slim/non-slim |
| `public.ecr.aws/docker/library/golang:1.24-bookworm@sha256:1a6d4452c65dea36aac2e2d606b01b4a029ec90cc1ae53890540ce6173ea77ac` | Go | All Go 1.21–1.26 majors + alpine/bullseye/bookworm |
| `public.ecr.aws/docker/library/rust:1.85-slim@sha256:9f841bbe9e7d8e37ceb96ed907265a3a0df7f44e3737d0b100e7907a679acb36` | Rust | All Rust 1.75–1.95 + slim/non-slim + bullseye |
| `public.ecr.aws/docker/library/eclipse-temurin:21-jdk-jammy@sha256:25d1276565738d3c805e632a4542c3a7598866ef967f4def6544c15de3a74b14` | Java (JDK) | All Java 17/21 jdk-jammy/noble variants |
| `public.ecr.aws/docker/library/gcc:13-bookworm@sha256:930f2ebe239275fa67226654cb79273ea34eee672ae61c8a39f689c37fb7ac5c` | C / C++ (GCC) | All GCC 12/13/14/15 variants |
| `public.ecr.aws/docker/library/ruby:3.3-slim-bookworm@sha256:e76733e94b3a5893e4a141024ef3a583dc10781dc24becebf74f9c9f9a33e3df` | Ruby | All Ruby 3.2/3.3/3.4 + slim/non-slim |

#### Build tools and SDKs

| Image reference | Family | Covers |
|---|---|---|
| `public.ecr.aws/docker/library/maven:3.9.9-eclipse-temurin-21@sha256:3a4ab3276a087bf276f79cae96b1af04f53731bec53fb2e651aca79e4b10211e` | Maven | All Maven + temurin-17/21 variants |

#### Distro bases (for minimal or custom images)

| Image reference | Family | Covers |
|---|---|---|
| `public.ecr.aws/docker/library/debian:bookworm-slim@sha256:4724b8cc51e33e398f0e2e15e18d5ec2851ff0c2280647e1310bc1642182655d` | Debian | All Debian bookworm/bullseye/12.x slim variants |
| `public.ecr.aws/docker/library/ubuntu:24.04@sha256:0d39fcc8335d6d74d5502f6df2d30119ff4790ebbb60b364818d5112d9e3e932` | Ubuntu | All Ubuntu 22.04/24.04/jammy variants |

The machine-readable source of truth is `scripts/canonical_base_images.py`.

**Final runtime stage only.** The final `FROM` in `environment/Dockerfile` is
what agents and verifiers run in. Earlier builder stages may use
task-appropriate toolchain images (e.g., a `golang:…` builder copying a binary
into a minimal runtime).

### Using a non-canonical base image

Tasks may use a base image not on this list if there's a genuine reason — for
example, a runtime the canonical list doesn't cover, a hardware-specific image,
or a stack that requires a niche distro. The acceptance gate works as follows:

| Final runtime image | Justification | Result |
|---|---|---|
| Canonical (digest matches table above) | Not required | Passes |
| Non-canonical | Present and credible (Dockerfile comment or task `README.md`) | Passes; surfaced to reviewers |
| Non-canonical | Empty / missing / boilerplate | Blocked |

Example Dockerfile justification:

```dockerfile
# Non-canonical base image: needs CUDA 12.4 runtime not covered by canonical images.
FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04@sha256:…
```

Or add a `README.md` section titled `## Non-canonical base image` with the
rationale.

At submission, also select **No** on the canonical-base-image field and include
the same justification. Platform eval checks both.

Local check:

```bash
python3 scripts/check_canonical_base_image.py tasks/<task-name>
python3 scripts/check_canonical_base_image.py tasks/<task-name> --strict
```

## 3. Make Builds Reproducible

Pin all dependencies and avoid nondeterministic build steps.

Pin language dependencies with lockfiles:

| Ecosystem | Acceptable pinning |
|---|---|
| Python | `requirements.txt` with exact versions (`==`), `uv.lock`, or `poetry.lock` |
| Node | `package-lock.json`, `pnpm-lock.yaml`, or `yarn.lock` |
| Rust | `Cargo.lock` |
| Go | `go.mod` and `go.sum` |
| JVM | Pinned Maven/Gradle dependency locks where possible |

Direct `pip install` / `apt-get install` lines in the Dockerfile must also pin
versions (see `run_static_checks.py`).

Avoid:

- `apt-get upgrade`
- Unpinned `npm install` without a lockfile
- Runtime package downloads in `tests/test.sh` or `solution/solve.sh`
- Nondeterministic `curl | sh` without a pinned version and checksum

## Related Edition 2 Rules

These Dockerfile policies work together with existing Edition 2 gates:

- Set `WORKDIR /app` (or another real working directory).
- Install `tmux` and `asciinema` in the agent image.
- Do not `COPY` `solution/` or `tests/` into the image.
- Do not create reserved Harbor paths (`/tests`, `/solution`, `/oracle`).
- Install verifier-only Python packages in the Dockerfile; `tests/test.sh` runs
  `python -m pytest` only.
- Set `[environment].allow_internet = false` unless documented otherwise.

See `default-template/environment/Dockerfile` for the minimal Python template.
