# KAN-25 — Static preparation and controlled validation

## Historical static preflight

- Repository identity: `CodingMancer/docker-lab`.
- Branch: `feature/KAN-25-dockerfile-optimization`.
- Starting HEAD: `4a9d0e03f5a79b3d9ba0ec5b9780f773d62ffd3f`.
- No tracked/staged changes or existing KAN-25 directory before implementation;
  only root `.DS_Store` was untracked and left untouched.
- Flask 3.1.3 published metadata was reviewed: direct version exists, is not
  yanked, and requires Python >=3.9, compatible with the chosen 3.12 family.
  Transitive package resolution and installation have not been tested.
- Docker resources were not queried or changed in this static phase. Proposed
  image tags/container names are not reserved; collisions must be checked before
  any later runtime work. No dependencies were installed locally.

## Historical static validation

Completed: Python AST/in-memory compilation passed without importing Flask or
writing bytecode. Static Dockerfile review confirmed shared base, runtime command,
non-root identity, target import path and manifest; baseline source-before-pip
ordering versus optimized manifest-first builder/runtime ordering. Exec-form CMD
JSON parsed, and `.dockerignore` allowlist includes only required build inputs.
Markdown fences/local links, embedded Bash syntax, whitespace and targeted
privacy/file-mode checks passed. No temporary/generated files appeared in the lab.
Hadolint was not available; no Dockerfile frontend/build validation was performed.
Dependency version compatibility was checked against published Flask metadata,
not by installing/resolving packages. External-link availability and rendered
Markdown were not tested. Compilation parses the application without
importing Flask, executing a server, or creating Python cache files. Dockerfile
review is static, not proof of build success. No measured optimization or image
security result is implied.

## Experiment and evidence matrix

Statuses below reflect the controlled session documented afterward. Repeat
execution requires approval; keep previous labs and retained data outside scope.

| Stage | Expected observations and evidence | Status |
| --- | --- | --- |
| Baseline inventory | Verify context/platform/Engine, resource IDs/states and image identities; tags/names unused or approved; protect existing workloads | Passed; scope/limits below |
| Initial builds | Build only the two KAN-25 variants, bounded deadlines, record base digest, platform, resolved packages and full plain build logs | Passed; scope/limits below |
| Unchanged control | Rebuild unchanged inputs; record cache hits and elapsed times for each variant | Passed; scope/limits below |
| App-only experiment | Separate temporary contexts/tags, identical dependency inputs, harmless source comment change; compare baseline pip rerun with optimized cached pip step | Passed; scope/limits below |
| Size/history | Compare inspect Size and history plus builder logs; distinguish logical image size from compressed/incremental disk size | Passed; scope/limits below |
| Dependencies | Record resolved versions in both images; flag dependency/base differences as confounders rather than calling builds identical | Passed; scope/limits below |
| Default-port runtime | Unique names, no network/ports/mounts, bounded readiness; both variants return /health 200 healthy JSON and unknown route 404 | Passed; scope/limits below |
| Configurable port | Fresh approved containers with APP_PORT=8080 and internal requests to 8080; equivalent results, no host publication | Planned |
| User/privileges | Image Config.User and runtime UID/GID 10001, root-owned readable application/dependencies, non-privileged, capabilities dropped, no mounts/host ports | Passed; scope/limits below |
| Shutdown | SIGTERM via scoped stop, record container exit code/error and logs before removal; distinguish stopped from removed | Passed; scope/limits below |
| Cleanup | Remove only verified session containers; retain images; compare all unrelated inventories; list remaining experiment contexts/tags | Passed; scope/limits below |

## Remaining untested scenarios and limits

The controlled tests below cover builds, cache, image size/history, default-port
HTTP, SIGTERM, package equivalence, ARM64 runtime, and scoped privilege checks.
APP_PORT override/invalid configuration, other platforms, concurrent/slow requests,
failure recovery, and vulnerability scanning remain untested. No claim of production suitability, CVE absence, a general performance/size
improvement, or bit-for-bit reproducibility. Direct Flask version is
fixed, transitive versions are not locked and base tags are not digest-pinned.
Cached versus newly resolved dependencies can confound the planned comparison.
No Docker lifecycle/build/pull occurred during the earlier static phase. The
later authorized session below performed scoped builds/runtime work. No UTM
access, previous-lab edits, staging, commit, push, or PR creation occurred.


## Controlled build and runtime session

These results are directly observed, not operator-reported. Local usernames,
absolute repository/temporary paths, and unrelated workload names are omitted.
Only README.md and VALIDATION.md were changed during this phase.

Preflight recorded UTC `2026-12-28T10:40:11.013185+00:00`; cleanup completed UTC
`2026-12-28T10:42:23.824463+00:00`.

### Preflight and build environment

Verified branch `feature/KAN-25-dockerfile-optimization` and HEAD
`4a9d0e03f5a79b3d9ba0ec5b9780f773d62ffd3f`, no tracked/staged edits, and exactly
the seven intended lab files plus untracked root `.DS_Store`. Both Dockerfiles
and this validation plan were reviewed before execution.

Engine `29.10.2`, Linux `aarch64`, storage driver `overlayfs`, context
`desktop-linux`; Buildx `v0.39.0`. A filtered container-name/label lookup preceded
the baseline and two network listings matched. No KAN-25 names/tags existed.

Read-only baseline commands used formatted `docker ps -a`, `docker image ls
--no-trunc`, `docker network ls`, and `docker volume ls`. Captured baseline:
seven exited containers, five networks, four volumes, and eleven tagged-image
entries. KAN-21's named volume, KAN-22's bridge, and retained KAN-24 volume/image
were present. Protected workload contents were not inspected.

Both builds resolved the same base:
`python:3.12.16-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`.
Existing base/cache state was not cleared. All builds had a 600-second outer
deadline and used `time.monotonic()` around the complete Docker CLI subprocess,
with captured plain stdout/stderr; timings include CLI/export overhead.

### Builds and cache behavior

Initial build commands, each repeated unchanged for the control:

```bash
docker --context desktop-linux build --progress=plain -f kan25-dockerfile-optimization/Dockerfile.baseline -t kan25-flask:baseline kan25-dockerfile-optimization
docker --context desktop-linux build --progress=plain -f kan25-dockerfile-optimization/Dockerfile.optimized -t kan25-flask:optimized kan25-dockerfile-optimization
```

Two separate temporary directories outside the repository received only `app.py`,
`requirements.txt`, both Dockerfiles, and `.dockerignore`. Every copied file was
byte-compared with source before editing. Each temporary app received the same
comment-only addition, and its syntax parsed. Other copied inputs were unchanged.
Canonical source hashes were checked again; no repository app edits occurred.
App-change commands used those directories (variables below sanitize their paths):

```bash
docker --context desktop-linux build --progress=plain -f "$BASELINE_CONTEXT/Dockerfile.baseline" -t kan25-flask:baseline-appchange "$BASELINE_CONTEXT"
docker --context desktop-linux build --progress=plain -f "$OPTIMIZED_CONTEXT/Dockerfile.optimized" -t kan25-flask:optimized-appchange "$OPTIMIZED_CONTEXT"
```

| Phase | Variant | CLI exit | Elapsed seconds | Dependency-install evidence |
| --- | --- | --- | --- | --- |
| initial | baseline | 0 | 2.969 | pip ran; Successfully installed output |
| initial | optimized | 0 | 2.310 | pip ran; Successfully installed output |
| unchanged | baseline | 0 | 0.390 | pip step CACHED |
| unchanged | optimized | 0 | 0.630 | pip step CACHED |
| appchange | baseline | 0 | 2.189 | pip ran; Successfully installed output |
| appchange | optimized | 0 | 0.355 | pip step CACHED |

The changed baseline COPY invalidated its later pip layer; its log again showed
Collecting/Downloading and Successfully installed. Optimized builder requirements
inputs did not change, and its pip step printed `CACHED`. Both unchanged controls
also printed pip `CACHED`. This supports the expected cache mechanism, not a
universal speedup. The optimized unchanged sample was slower than baseline;
ordered runs, shared/warm caches, network variability, and one sample per case
preclude broad timing conclusions. App-change installation logs reported the
same package versions; no dependency drift was observed in this run.

### Image identities, size, and history

All inspected images were Linux ARM64. Image IDs below are index identities and
may change with generated attestations even when application layers are cached.

| Phase / variant | Image ID | Logical Size (bytes) |
| --- | --- | --- |
| initial / baseline | `sha256:b0eea1ba6b900bdbb536d23c58a97b7d26db487bf6f7937145f6c284ac21cf84` | 220,670,009 |
| initial / optimized | `sha256:bd59799caed7f55919528f3593d0f8c23fcf1dfbb13a5154d944acccd7686b5f` | 218,330,494 |
| unchanged / baseline | `sha256:cbe9dd15ba9267bbfcbfeaf3edfd7719979ff7ff31d18c0b850102708579b8b4` | 220,670,009 |
| unchanged / optimized | `sha256:139f9315c556a0fd9d544edc26b8732a18da0bd1517d6ed5a27c30a345385ab0` | 218,330,494 |
| appchange / baseline | `sha256:609b3144fa3dc7afbf8d2cdd9d8ab2bcbe7add5240eb66b39e6f2da7b6546ecc` | 220,669,974 |
| appchange / optimized | `sha256:1295f5d1bef803df281e6c94d8d2d01b6429f8b580ea3ae39929e61a51c4b8fd` | 218,330,527 |

The main images tested at runtime were the unchanged-control IDs. Optimized was
2,339,515 bytes (~2.23 MiB, 1.06%) smaller in inspect's
logical Size. This is not compressed registry transfer size or incremental disk
consumption, and cannot be attributed exclusively to stage boundaries: baseline
also retains pip cache and requirements in its final image. Both images reported
eight filesystem layers; layer count alone did not predict smaller size.

Read-only inspection used:

```bash
docker --context desktop-linux image inspect kan25-flask:baseline kan25-flask:optimized
docker --context desktop-linux history --no-trunc kan25-flask:baseline
docker --context desktop-linux history --no-trunc kan25-flask:optimized
docker --context desktop-linux history --no-trunc --format '{{json .}}' kan25-flask:baseline
docker --context desktop-linux history --no-trunc --format '{{json .}}' kan25-flask:optimized
```

Selected history: baseline pip-install layer `7.29MB`, source/requirements COPY
`16.4kB`; optimized dependency COPY `5.84MB`, app COPY `12.3kB`. These are Docker's
rounded history values, not a complete accounting of the exact total difference.
The optimized final history has no pip-install RUN from its builder; build logs
retain that activity. Discarded builder layers/cache still occupy host storage
and were not pruned.

Build logs included pip's root-user warning during image construction. Dependency
installation ran as root in build stages only; both runtime containers were
verified non-root. This is not evidence of host dependency installation.

### Runtime equivalence and security observations

Each main image was run sequentially with a unique name:

```bash
docker --context desktop-linux run --pull=never -d --name kan25-flask-baseline --label lab=KAN-25 --network none --cap-drop ALL --security-opt no-new-privileges=true kan25-flask:baseline
docker --context desktop-linux run --pull=never -d --name kan25-flask-optimized --label lab=KAN-25 --network none --cap-drop ALL --security-opt no-new-privileges=true kan25-flask:optimized
```

Readiness was bounded to 30 seconds with in-container standard-library HTTP
requests (2-second socket timeout). Detailed probes used 3-second timeouts,
parsed JSON and asserted both status/body values; no Flask test-client substitution
or host port was used. Equivalent container-scoped command shape:

```bash
docker --context desktop-linux exec kan25-flask-baseline python -c '<HTTP-and-inspection-probe>'
docker --context desktop-linux inspect kan25-flask-baseline
docker --context desktop-linux logs --tail 20 kan25-flask-baseline
```

The placeholder is a summarized multi-line Python probe, not a runnable command.
It requested `/health` and `/unknown` with `http.client`, inspected UID/GID and
application/dependency ownership, enumerated package versions through
`importlib.metadata`, checked tool availability via `shutil.which`, and read
`CapEff`/`NoNewPrivs` from its own `/proc/self/status`. Repeated for optimized.

| Check | Baseline | Optimized |
| --- | --- | --- |
| GET `/health` | 200, `{"status":"healthy"}` | Same |
| GET `/unknown` | 404, `{"error":"not found"}` | Same |
| UID/GID and Config.User | 10001:10001 | Same |
| Application/dependency owner | root (UID 0), app not writable by runtime user | Same |
| Effective capabilities / NoNewPrivs | all zero / 1 | Same |
| Network / ports / mounts | none / no published bindings / empty mounts | Same |
| Privileged flag | false | false |
| gcc, g++, make on PATH | absent | absent |
| pip / Python on PATH | present from base | present from base |
| SIGTERM stop | exited 0, empty stored error | Same |

Dependency versions matched between main images:

```text
Flask==3.1.3
Jinja2==3.1.6
MarkupSafe==3.0.4
Werkzeug==3.1.9
blinker==1.9.0
click==8.5.1
itsdangerous==2.2.0
```

No runtime compiler was required or installed by either Dockerfile. The PATH
checks are not an exhaustive filesystem/package audit, and absence of build
tools does not prove absence of vulnerabilities. Pip remains in the Python base;
this optimization did not produce a tool-free/minimal-distroless image.
Only the main images were HTTP-tested; app-change variants were built and their
comment-only source differences checked, not separately run. APP_PORT override,
invalid ports, HTTP methods beyond GET, slow clients, and concurrent load were
not exercised.

### Shutdown, cleanup, and preservation

Each API was stopped with a 10-second grace period (30-second outer deadline),
inspected before removal, and its logs captured. Both exited 0. The exact tested
container identities and completed exit evidence:

| Variant | Container ID | Exit | FinishedAt (UTC) |
| --- | --- | --- | --- |
| baseline | `55b00f1616cc618c2bfc1670efe8d320008d51bf03e450d3ab345aeccacd7807` | 0 | `2026-12-28T10:41:49.803524754Z` |
| optimized | `d9eddfbefc35c788b87e6a2d1495cd8f03839185c74b7f30afaaafb1de3c4e9e` | 0 | `2026-12-28T10:41:51.715365297Z` |

Commands were container-scoped; analogous commands used for optimized:

```bash
docker --context desktop-linux stop --timeout 10 kan25-flask-baseline
docker --context desktop-linux inspect kan25-flask-baseline
docker --context desktop-linux logs --tail 20 kan25-flask-baseline
```

Before removal, all unrelated inventories were compared, both targets' lab labels,
exact IDs/names and stopped state were verified, then only those IDs were removed:

```bash
docker --context desktop-linux rm 55b00f1616cc618c2bfc1670efe8d320008d51bf03e450d3ab345aeccacd7807
docker --context desktop-linux rm d9eddfbefc35c788b87e6a2d1495cd8f03839185c74b7f30afaaafb1de3c4e9e
```

The two owned temporary build contexts were removed only after checking their
file set/checksums and exact app-comment delta. Evidence logs remained outside
the repository. All four image tags (`baseline`, `optimized`, `baseline-appchange`,
`optimized-appchange`) were intentionally retained for review; no image or build
cache pruning/removal was performed.

Final metadata inventory matched the baseline for all seven prior containers,
five networks and four volumes. All eleven pre-existing image-tag/ID entries
remained unchanged; four KAN-25 tags increased that count to fifteen. KAN-21's
volume, KAN-22's original bridge identity, and retained KAN-24 data/image remained
present. No new networks or volumes were created. This establishes preservation
of the captured metadata, not unrelated data contents or application health.

Canonical app.py, requirements.txt, Dockerfiles and dockerignore hashes remained
unchanged. Only README.md and VALIDATION.md were updated. `.DS_Store` remained
untouched. No earlier labs, UTM, Git configuration, staging, commits, pushes, or
PRs were changed. Measured results do not supersede the remaining limitations.
