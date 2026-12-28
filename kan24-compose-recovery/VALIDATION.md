# KAN-24 — Preparation and completed controlled runtime validation

## Completed preparation

- Confirmed branch `feature/KAN-24-compose-recovery`, starting HEAD
  `0d1e4b4c34065a868250d16098dcf1051aeffe5a`, no tracked modifications, and only
  untracked `.DS_Store` before implementation. It remained untouched.
- Read-only Engine connectivity succeeded on `desktop-linux`: Engine `29.10.2`,
  Linux `aarch64`. Compose inventory showed one unrelated exited project (local
  config path/name omitted); no `kan24-counter-lab` project or container appeared.
- Network/volume inventory had no `kan24-counter-lab_default` or
  `kan24-counter-lab_counter-data`. The `kan24-counter-api` image query was empty.
  This was a point-in-time collision check, not a reservation or health test.
- Implemented only the dedicated directory. No earlier application's code is
  imported, copied, or modified. The small `.dockerignore` is justified to allow
  only image build inputs and exclude documentation/local artifacts.

## Static checks

Completed: Python AST/in-memory compilation passed without execution or bytecode
files; Compose `config --quiet` exited 0 and `config --services` printed `api`.
Normalized configuration review confirmed one service, default network, one
project-owned named-volume mount, no published ports, and `on-failure:3`.
Dockerfile static review checked version-specific base, non-root ownership/user,
exec-form startup/healthcheck JSON, and restricted build context. Markdown fences,
local links, embedded Bash syntax, whitespace, and targeted privacy checks passed.
Hadolint was not available; Dockerfile review was manual/static.
No Dockerfile build/layer or application behavior was executed. External-link
availability and rendered Markdown were not tested. Python compilation/AST and Compose
configuration validation do not execute the service, build an image, or prove
persistence, startup ownership, HTTP behavior, or automatic recovery.

## Runtime acceptance plan and final status

Use [README instructions](README.md) after explicit runtime approval. Keep the
project/file/context options fixed; stop on collisions or unexpected behavior.
Sanitize addresses, local paths, and unrelated workload identities in evidence.

| Stage | Expected outcome and evidence to collect | Status |
| --- | --- | --- |
| Baseline | Context/version/platform; names/IDs/states of existing containers/networks and volume names/drivers; dedicated namespace unused; no protected data inspection | Passed; see session evidence |
| Build | Only dedicated API built; resolved base/image digest and platform recorded; no changes to prior image tags; bounded build deadline | Passed; see session evidence |
| Startup | Project api/default network/named volume created; healthy within 60 seconds; actual UID/GID 10001; `/data` owner 10001 and mode 0700; no host ports or unexpected mounts | Passed; see session evidence |
| Initialization | New dedicated volume produces GET `/counter` 200 with counter 0 and GET `/health` 200 with healthy JSON; capture logs and exact responses | Passed; see session evidence |
| Increment | Bodyless POST `/increment` returns N+1 and later GET reads N+1; state-file JSON, mode/ownership inspected without changing it | Passed; see session evidence |
| Recreation | Container ID changes after forced recreation; same dedicated volume remains; counter remains N+1 and health passes | Passed; see session evidence |
| Failure preparation | Service healthy for at least 10 seconds; record ID/RestartCount/counter; bounded event collection prepared; confirm ownership before signaling | Passed; see session evidence |
| Process failure/recovery | Only API PID 1 intentionally killed; CLI result distinguished from main-process failure; within 60 seconds same ID, higher RestartCount, healthy GET and unchanged counter; capture logs/events | Passed; see session evidence |
| Graceful stop | Separate approved normal stop exits 0; restart-policy behavior distinguished from nonzero process failure | Passed; see session evidence |
| Ordinary cleanup | Project-scoped down removes only containers/default network; named volume and image remain; inventory comparisons match unrelated baseline | Passed; see session evidence |
| Post-down persistence | Later approved startup reuses retained volume and reads previous counter; final ordinary down retains state again | Planned |

Do not mark a stage complete from configuration success or expected output.
Record failures and bounded-timeout outcomes without silently retrying or changing
policy, ownership, storage, or unrelated resources. A transient failure exit may
require prearranged events to establish its cause after automatic restart.

## Additional scenarios explicitly untested

Corrupt JSON/schema, state disappearance, permission errors, read-only/full disks,
interruption before/after atomic replacement, orphan temporary files, directory
fsync errors, failed responses after committed increments, exhausted restart
budget, concurrent writers, daemon reboot, volume loss, backup restoration,
cross-network isolation, host-port access, and fresh-environment reproduction.
These are not implied by a future happy-path test. Data destruction using
`down --volumes` is excluded pending separate explicit approval.

During the earlier static implementation phase, no containers, networks, volumes,
or images were created, built, pulled, stopped, or removed. The later authorized
partial runtime session below supersedes that historical preparation status.
No UTM access, staging, commit, push, or PR creation occurred.


## Partial runtime session — December 28, 2026 (UTC)

The operator authorized runtime validation. This is directly observed evidence,
not a completed acceptance claim. The run stopped after detecting a changed
pre-existing network identity. No counter mutation, recreation, failure injection,
or cleanup followed the failed safety check.

### Preflight and baseline

Git branch was `feature/KAN-24-compose-recovery`, with only untracked `.DS_Store`
and the dedicated lab directory. Compose config parsed successfully; Engine
`29.10.2` was accessible through `desktop-linux` on Linux ARM64. Project-label
queries and resource names showed no KAN-24 collision. Source/build/config files
were recorded before testing and were not changed during this session.

Baseline inventory (unrelated workload names/paths omitted):

- Seven exited containers: five retained KAN-19/21 lab containers and two
  unrelated workload containers.
- Five networks: `bridge`, `host`, `none`, `kan22-bridge`, and one unrelated
  workload network. Default bridge ID at preflight: `7b117ecf7f31`.
- Three volumes: `kan21-data`, `kan21-volumes-data`, and an unrelated volume.
- Existing image tags included `kan20-health:v1`, `kan23-health-api:local`, Alpine,
  hello-world, curl, and unrelated workload images. No KAN-24 image existed.

Read-only baseline commands used formatted `docker ps -a`, `docker network ls`,
`docker volume ls`, and `docker image ls --no-trunc`. Project-label queries were
scoped to `com.docker.compose.project=kan24-counter-lab`. The KAN-21 named volume
and KAN-22 bridge were present.

### Build and startup — passed

```bash
docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml config --quiet
docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml build api
docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml up -d --no-build --pull never --wait --wait-timeout 60
```

Build and startup exited 0. Python subprocess wrappers imposed 600-second build
and 90-second startup deadlines, in addition to Compose's 60-second readiness
limit. The build downloaded required base-image layers; no unrelated image tag
was explicitly pulled or built. Base resolved to
`python:3.12.16-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`.

Built image: `sha256:7709d8d40c38bf2bc86a16b3b0166e6392e412c70a35bdce24dd346d35d65bc6`.
Container: `8910b96379248c669b33715ab8b5264d9b30bcdd020eea2ae447f5c27d80a4d4`.
Process started: `2026-12-28T08:47:32.912991673Z`.

Compose created only its requested default network, named volume, and API
container. Read-only inspection after the safety failure reported:

```text
Status=running
Health=healthy
Mount=kan24-counter-lab_counter-data
Network=kan24-counter-lab_default
PortBindings={}
```

Selected API logs showed repeated local healthcheck requests returning HTTP 200
between `08:47:43` and `08:48:19` UTC. Docker healthcheck success also requires the
configured healthy JSON check, but a separate direct `/health` request was not
performed. Runtime UID/permissions were not yet checked.

### Safety-check failure — stopped

Before issuing any counter HTTP requests, post-start inventories were compared
with baseline. The existing container metadata matched, but the network baseline
subset check failed:

```text
Missing baseline entry: 7b117ecf7f31 bridge bridge
Added entry:           95ce703cb1a1 bridge bridge
Expected new entry:    74a6191ef520 kan24-counter-lab_default bridge
```

The KAN-22 and unrelated/host/none network entries remained present in this
comparison. No command requested default-bridge recreation. Docker Desktop
idle/startup behavior caused a similar observation in KAN-22, but this session's
cause has **not** been investigated or verified. That earlier explanation is not
proof of this event's cause. No settings, restart, repair, or network mutation
was attempted in response.

Only read-only network listing, KAN-24 container inspection, and API logs were
collected after the failed safety check. Full post-run volume/image comparisons
were not reached; unchanged unrelated data or resource health is not claimed.

### Outstanding work and retained resources

- Initial build/startup and Docker healthy status: observed.
- Direct health/counter requests, initialized value, increment and persisted
  value: **not performed**.
- Container recreation and persistence comparison: **not performed**.
- Controlled nonzero failure, restart count/exit evidence, recovery: **not performed**.
- Controlled shutdown, project cleanup, final complete preservation comparison:
  **not performed**, because safety instructions required stopping.

The API remains running; `kan24-counter-lab_counter-data`,
`kan24-counter-lab_default`, and `kan24-counter-api:local` remain available.
The running service will continue its configured health checks. No cleanup or
volume deletion was attempted. Review the default-bridge identity change before
explicitly authorizing either continuation or project-scoped cleanup. No host
port publication, UTM access, prior lab file edits, staging, commit, push, or PR
creation occurred. Only README.md and VALIDATION.md were updated for this run.


## Authorized continuation — December 28, 2026 (UTC)

The operator accepted the investigated default-bridge identity change as a
baseline exception and authorized resuming the existing project. The investigation
observed cached network inventory followed by Desktop engine startup; the current
bridge creation timestamp fell during daemon initialization. Those observations
strongly support startup recreation, without an explicit bridge-recreation event.
No confirmation is inferred from the ID change alone.

### Resume preflight — passed

Expected branch and only untracked lab directory/`.DS_Store` were confirmed.
Inventory comparison exactly matched the previously observed state, allowing only
the acknowledged `7b117ecf7f31` -> `95ce703cb1a1` default-bridge replacement and
the expected KAN-24 resources. All seven unrelated container baseline entries,
other network entries, three prior volume entries, and prior image-tag/ID entries
were preserved. KAN-21/KAN-22 resources remained present. No new collision or
unexpected inventory change was found.

The exact initial API container was running/healthy with restart count 0,
`on-failure` maximum retries 3, only its dedicated `/data` volume, default project
network, and no published host ports. No prior source or Compose changes were
made during this continuation.

### Counter, state, and permissions — passed

A project-scoped Python HTTP probe ran via:

```bash
docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml exec -T api python -c '<counter-and-permissions-probe>'
```

The placeholder denotes the multi-line standard-library probe used in this
session, not a command to copy verbatim. It used `http.client.HTTPConnection`
with service name `api`, port 8000 and a three-second socket timeout. Requests
were sequential; each response was parsed as JSON and asserted equal to the
expected value. It also read `/data/counter.json` and inspected ownership/modes.
Observed output summarized without private addresses:

| Operation | Status / result |
| --- | --- |
| GET `/health` | 200, `{"status": "healthy"}` |
| GET `/counter` before increment | 200, `{"counter": 0}` |
| POST `/increment`, no body | 200, `{"counter": 1}` |
| GET `/counter` after increment | 200, `{"counter": 1}` |
| Persisted JSON | `{"counter": 1}` |
| Process UID/GID | `10001:10001` |
| `/data` owner/mode | UID 10001, mode 0700 |
| State file mode | 0600 |

No host port was published. The probe completed with CLI exit 0.

### Recreation persistence — passed

```bash
docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml up -d --no-build --pull never --force-recreate --wait --wait-timeout 60 api
```

The command exited 0 within a 90-second outer timeout, and the API became
healthy. An additional project-scoped Python GET `/counter` returned HTTP 200
with `{"counter": 1}`. Volume identity remained unchanged.

| Evidence | Value |
| --- | --- |
| Before container ID | `8910b96379248c669b33715ab8b5264d9b30bcdd020eea2ae447f5c27d80a4d4` |
| After container ID | `3e023ee1a3b6957edcae871f6940cf8f104295b765395e0ccccdefb00cc40264` |
| Recreated process start | `2026-12-28T09:09:59.90138738Z` |
| Persistence check completion | `2026-12-28T09:10:05.751886+00:00` |
| Volume | `kan24-counter-lab_counter-data` |

### Recovery harness failure — stopped before signal

Before injection, the harness read the new container by its exact ID and
verified project/service labels, healthy status, restart policy `on-failure:3`,
private/default PID namespace, non-privileged configuration, and the named volume.
The recorded restart count was 0 and counter 1 had just been verified.

The local harness attempted to parse Docker's nanosecond `StartedAt` timestamp
using `datetime.fromisoformat` to check the ten-second startup threshold. It
failed before event collection or signal execution:

```text
ValueError: Invalid isoformat string: '2026-12-28T09:09:59.90138738+00:00'
```

The local Python parser did not accept this timestamp precision. This is a test
harness failure, not evidence of API or storage failure. **No SIGKILL was sent,
no event observer was started, and no automatic-restart result was measured.**
No repairs, alternate failure mechanism, or further resource mutations were
attempted. Approval is needed to revise the timestamp handling and resume.

### Point-in-time disposition and limitations after the harness failure

The recreated container, project default network, named volume, and built image
remain in place. Last observed API health was healthy, counter 1, restart count
0; this is not a new health observation after the tooling error. No controlled
final shutdown, final cleanup, or post-cleanup baseline comparison occurred.
Resource-preservation comparison was completed at resume preflight, not after
all experiments. Volume contents of unrelated workloads were never accessed.

Health, initialization, increment, disk JSON, non-root ownership, and recreation
persistence passed. Process-failure exit evidence, automatic recovery/restart-count
increase, verified final shutdown exit, ordinary cleanup and post-down persistence
remain pending. Corruption, disk-full/read-only errors, concurrent writers,
full crash durability, fresh-environment reproduction, and production readiness
remain untested. No earlier lab resources/files, UTM settings, Git staging,
commits, pushes, or PRs were changed. `.DS_Store` remained untouched.


## Timestamp correction, successful recovery, and cleanup — December 28, 2026 (UTC)

This authorized continuation completed the recovery and cleanup checks. Earlier
paused-session statements above describe historical states, not the current
resource disposition. No application, Dockerfile, Compose, or dockerignore edits
were made. Only this record and README were updated.

### Temporary timestamp parser correction

The local Python 3.7 parser rejected Docker's eight-digit fractional seconds in
`2026-12-28T09:09:59.90138738+00:00`. A temporary harness helper outside the
repository normalized fractional seconds to six digits and converted `Z` to
`+00:00` before `datetime.fromisoformat`. Explicit offsets were preserved;
timestamps/clocks were not changed. Truncation discards less than one microsecond,
which is immaterial to the ten-second startup-age check.

```python
def docker_time(value):
    match = re.fullmatch(
        r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})',
        value,
    )
    if not match:
        raise ValueError('Unsupported Docker timestamp')
    seconds, fraction, zone = match.groups()
    normalized = seconds + '.' + ((fraction or '') + '000000')[:6]
    normalized += '+00:00' if zone == 'Z' else zone
    return datetime.datetime.fromisoformat(normalized)
```

The temporary helper imports `re` and `datetime`. Five representative cases passed:
8-digit and 9-digit fractions with `Z`, no fraction with `Z`, a short fraction
with `+00:00`, and a 9-digit fraction with `-05:00`. An additional equality check
confirmed equivalent instants across `Z` and `-05:00`. The actual Docker startup
timestamp then parsed successfully and established the container had run more
than ten seconds. No developer tools were repaired or reconfigured.

### Preflight and isolated failure mechanism

Inventory comparison matched the acknowledged running baseline exactly, including
the recreated API identity, existing default bridge exception, prior containers,
networks, volumes, and image tags/IDs. API health was healthy; restart count 0;
GET `/counter` returned HTTP 200 with `{"counter": 1}`. Ownership checks confirmed
project `kan24-counter-lab`, service `api`, `on-failure` maximum retries 3,
non-privileged/private PID namespace, its dedicated volume, and no host ports.

A read-only in-container check verified `/proc/1/cmdline` was `python app.py` and
`/proc/1/status`'s caught-signal mask included SIGINT. The one injected failure
used **SIGINT**, not the earlier planned SIGKILL. Python's default caught handler
raises `KeyboardInterrupt`; the API does not catch it, so it exits nonzero.
This avoided changing application code or using Docker kill/stop as the failure
mechanism. It tests exception-driven process recovery, not an abrupt power loss
or forced-kill durability scenario.

A bounded Docker event observer was started before signaling, filtered by the
exact container ID and type `container`, with a 60-second observation horizon.
It was terminated client-side after successful evidence collection; no daemon
operation was stopped. The actual signal command was:

```bash
docker --context desktop-linux exec 3e023ee1a3b6957edcae871f6940cf8f104295b765395e0ccccdefb00cc40264 python -c 'import os,signal; assert os.getpid()!=1; os.kill(1,signal.SIGINT)'
```

The signal sender's CLI exit was 0; **the API main-process die event recorded
130**. These are different processes and results. API logs contained
`KeyboardInterrupt`. Automatic health recovery was polled for at most 60 seconds.

| Evidence | Observed result |
| --- | --- |
| Container ID before/after restart | `3e023ee1a3b6957edcae871f6940cf8f104295b765395e0ccccdefb00cc40264` (unchanged) |
| Restart count | `0` -> `1` |
| Signal observation window began | `2026-12-28T09:36:13.000391+00:00` |
| New process StartedAt | `2026-12-28T09:36:14.261594428Z` |
| Recovery verification complete | `2026-12-28T09:36:20.697186+00:00` |
| GET `/health` after recovery | HTTP 200, `{"status": "healthy"}` |
| GET `/counter` before/after | HTTP 200, `{"counter": 1}` unchanged |

Captured exact-container lifecycle events:

| Event | UTC timestamp | Main-process exit |
| --- | --- | --- |
| `die` | `2026-12-28T09:36:14.217527720Z` | 130 |
| `start` | `2026-12-28T09:36:14.309199678Z` | not applicable |
| `health_status: healthy` | `2026-12-28T09:36:19.468441041Z` | not applicable |

The observed die/start/healthy sequence plus RestartCount increase supports an
automatic restart under the existing policy. No manual start or second signal
was issued. Counter survival was checked by HTTP after recovery; independent
post-restart disk JSON was not reread in this final stage (it was read after the
initial increment).

### Controlled shutdown and scoped cleanup — passed

Only after recovery passed, all baseline inventory entries were compared again
and matched. Exact project membership and volume attachment were checked before:

```bash
docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml stop --timeout 10 api
docker --context desktop-linux inspect kan24-counter-lab-api-1
docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml down --timeout 10
```

Stop and down had outer deadlines of 30 and 45 seconds; both exited 0.
The API was inspected as exited, exit code `0`, empty
stored error, FinishedAt `2026-12-28T09:36:49.03185643Z`.

Only the project container and default network were removed. No volume/image
removal flags, global prune, unrelated lifecycle actions, or UTM access occurred.
Post-cleanup inventories matched expected baseline adjustments exactly:

| Resource | Final result |
| --- | --- |
| Containers | Seven prior containers; only KAN-24 container removed |
| Networks | Five prior networks, including acknowledged default bridge and original KAN-22 ID; only KAN-24 default network removed |
| Volumes | Four volumes, including retained KAN-24 and all three prior volumes |
| Image tags/IDs | All 11 baseline entries retained unchanged, including KAN-20/KAN-23 and KAN-24 |

No KAN-24 project-labeled containers or networks remained. The retained volume
reported `local` driver, project label `kan24-counter-lab`, and lab label `KAN-24`.
Retained image: `sha256:7709d8d40c38bf2bc86a16b3b0166e6392e412c70a35bdce24dd346d35d65bc6`.
Cleanup verification completed at `2026-12-28T09:36:49.606365+00:00`.

No volume contents belonging to unrelated workloads were inspected. Preservation
is established for captured inventory metadata, not all stored data or application
health. KAN-21 volumes and KAN-22 network remained present and unchanged at that
level. `.DS_Store` was untouched; no staging, commits, pushes, or PRs occurred.

### Remaining limitations

A startup after completed `down` with the retained volume is still untested.
SIGKILL/power loss, concurrent writers, disk-full/read-only/corrupt state, exhausted
restart budgets, daemon reboot recovery, backup restoration, complete crash
atomicity/durability, host-port access, security assessment, and fresh-environment
reproduction remain untested. The successful SIGINT experiment is narrower than
a claim of recovery from every failure. No production-readiness claim is made.
