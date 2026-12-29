# KAN-27 — Static implementation and runtime acceptance plan

## Completed Git preflight

- Repository `CodingMancer/docker-lab`, branch
  `feature/KAN-27-infrastructure-operations`, starting HEAD
  `edf0275980465f14baedeef0b1571847da31a4c4`.
- No tracked/staged edits, only pre-existing untracked root `.DS_Store`.
- Dedicated directory did not exist. Only that directory was created/edited.
  Earlier lab files, branches, stash and backups were not modified.

## Static validation

Initial implementation checks: Python AST/in-memory compilation passed. Isolated pure-validator
checks passed: 12 counter-schema cases (3 valid, 9 rejected), 9 POST-header cases,
and 6 CLI/default/error cases. No storage helper, marker helper, HTTP server,
healthcheck or signal handler was invoked. Static method/route review checked
GET/HEAD/POST dispatch and JSON 404/405 fallback with Allow headers.
Compose config parsed successfully, confirming the exact project/image, one
service, internal default network, dedicated named volume, Python healthcheck,
restart policy, resource limits and no published ports/external attachments.
The first structural check expected numeric JSON memory limits; this Compose
version emitted numeric strings. The checker normalized them to integers and
passed without changing the configuration. Normalized output contains local
absolute build paths and is not reproduced here.
Dockerfile/CMD and dockerignore consistency, Markdown fences/local links,
embedded Bash/Python syntax, whitespace, file modes and targeted privacy checks
passed. Hadolint was unavailable; no Dockerfile build/frontend or runtime check
was performed. External-link availability and rendered Markdown were not tested. No KAN-27 image was built, no service
started, no counter/marker changed, and no signal or runtime experiment executed.
Compose configuration validation is parsing only, not deployment evidence.

## Phase 2B — local error-handling regression

Completed using the host's Python 3.7 runtime, an ephemeral loopback HTTP server,
and automatically removed temporary state outside the repository. The initial
sandboxed attempt could not bind a socket; the permitted retry passed. No Docker
resources or signal handlers were exercised, and the container's Python 3.12
runtime remains untested.

- A 3013-byte deeply nested JSON fixture reproduced `RecursionError`, below the
  existing 4096-byte limit. `read_counter` now converts it to `StateError` through
  its existing explicit exception handling; schema and write logic are unchanged.
- Nested JSON, invalid syntax, wrong schema, oversized state, and invalid encoding
  were rejected by both reads and startup initialization. GET `/health`, GET
  `/counter`, and bodyless POST `/increment` each returned JSON 503 for every
  fixture. The state bytes remained unchanged after these operations.
- Missing state during a request returned 503 without creating a file. Explicit
  startup initialization created counter 0 with mode 0600; valid requests returned
  healthy JSON and incremented to 1. Reinitialization preserved that value.
- Nonempty POST `/increment` returned 400; POST to an unknown path returned 404;
  POST `/counter` returned 405. These rejected requests did not increment state.
- All 22 local HTTP requests passed. The temporary server was closed without
  signals. Python syntax, Compose configuration-only parsing, Markdown fences and
  local links, whitespace, file modes, and targeted privacy checks passed.

## Phase 3A — build passed; startup blocked by preservation check

Observed on December 28, 2026 UTC. Git remained on the expected feature branch
at `edf0275980465f14baedeef0b1571847da31a4c4`, with no tracked or staged edits;
only the pre-existing root `.DS_Store` and KAN-27 directory were untracked.
Context was `desktop-linux`; Engine 29.10.2 reported aarch64, 11 CPUs, and
8,319,303,680 bytes of allocated memory. The initial sandbox denied Docker socket
access; the permitted retry reached the Engine. No Docker settings were changed.

Preflight captured container identities and selected lifecycle metadata, image
tag/ID pairs, network identities/metadata, and volume creation/label metadata.
There were 7 containers (all stopped), 16 tagged image entries, 5 networks, and
4 volumes. No KAN-27 resource collision existed. Preserved resources included
the KAN-21 volume, KAN-22 bridge, KAN-24 volume, and KAN-23 through KAN-26 images.
Unrelated workload names and private network addresses are omitted here.

Actual commands included the following (run from the repository root):

```bash
docker context show
docker --context desktop-linux info --format 'Engine={{.ServerVersion}} Architecture={{.Architecture}} CPUs={{.NCPU}} MemoryBytes={{.MemTotal}}'
docker --context desktop-linux ps -a --no-trunc
docker --context desktop-linux image ls --no-trunc
docker --context desktop-linux network ls --no-trunc
docker --context desktop-linux volume ls
# Individual resource inspect commands captured metadata for comparison.
docker --context desktop-linux compose -p kan27-ops-capstone -f kan27-infrastructure-operations/compose.yaml config --quiet
docker --context desktop-linux compose -p kan27-ops-capstone -f kan27-infrastructure-operations/compose.yaml build --progress plain api
```

Configuration parsing and the bounded build passed. Compose issued an advisory
that `--progress` is preferably a global Compose flag; it did not fail the build.
The measured build-and-image-inspection interval was 2.218 seconds (one sample).
Image `kan27-ops-api:v1` was created with ID
`sha256:9347af62736131486c66e67ab1381c8c4038ea129863d603a378f5868d547fab`,
architecture arm64, configured user `10001:10001`, and size 210,885,246 bytes.
The resolved Python base digest was
`sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`.
These are image/configuration observations, not running-process verification.

Before executing startup, the preservation comparison detected replacement of
Docker's default bridge identity:

| Observation | Default bridge ID | Created timestamp UTC |
| --- | --- | --- |
| Pre-build baseline | `1a8027cb9d758f25d21187548d874e148d3989b127ed77ff2cea4863774888c5` | `2026-12-28T19:30:24.597692833Z` |
| Post-build observation | `09b618835d2d79d1283f3d6f4de033dc7454ffc479e3dbf5f34e027e52f4a404` | `2026-12-28T20:40:59.213781041Z` |

The replacement remained a local bridge with `Internal=false`. Its cause is
unconfirmed; timing alone does not prove an Engine restart or that the build
caused replacement. No attempt was made to restore or alter either identity.

Startup stopped before `compose up` executed. No KAN-27 container, network, or
volume exists. PID 1, effective UID/GID, fresh-volume permissions, initialization,
GET endpoints, health status, and actual runtime safeguard settings remain
untested. No increment, marker, signals, recreation, or cleanup was performed.
The built image was retained; no resources were deleted.

Post-build comparison found all 7 previous containers' selected metadata, all
4 volumes' selected metadata, all non-default networks, and all prior image
tag/ID pairs unchanged. Counts were 7 containers, 17 tagged image entries,
5 networks, and 4 volumes. Only the KAN-27 image was added to the tagged image
inventory. This establishes metadata preservation, not application health or
volume-content integrity. Review the bridge exception before authorizing resume.

## Phase 3C — controlled startup and ownership verification passed

Observed December 28, 2026, completing at `20:50:23.131530+00:00`. Repository,
branch, HEAD, and untracked-file scope matched the approved state. The existing
image matched the Phase 3A ID; it was not rebuilt or pulled. No KAN-27 container,
network, or volume existed before startup.

Desktop initially reported stopped while info/version queries returned cached
data. A read-only `system df` query caused idle-mode wake-up, after which Desktop
reported running. A fresh inventory was captured after that initialization.
Its default bridge was
`176b3b8ac76b2d290bda64a502199c8301710850b79a3e8ccb79a1263b33b3bd`,
created `2026-12-28T20:49:45.618577291Z`. This was the acknowledged startup bridge
exception; all prior containers, volumes, image tag/ID pairs, and non-default
networks matched the Phase 3A post-build baseline's selected metadata. No bridge
restoration was attempted. No KAN-27 namespace collision was found.

Actual command sequence included these commands from the repository root:

```bash
docker context show
docker desktop status
docker --context desktop-linux info --format 'Engine={{.ServerVersion}} Architecture={{.Architecture}} CPUs={{.NCPU}} MemoryBytes={{.MemTotal}}'
docker --context desktop-linux version --format 'Server={{.Server.Version}} API={{.Server.APIVersion}}'
docker --context desktop-linux system df --format '{{.Type}} Total={{.TotalCount}}'
docker desktop status
docker --context desktop-linux image inspect kan27-ops-api:v1
# Inventory and individual resource inspections as in Phase 3A, after wake-up.
docker --context desktop-linux compose -p kan27-ops-capstone -f kan27-infrastructure-operations/compose.yaml config --quiet
docker --context desktop-linux compose -p kan27-ops-capstone -f kan27-infrastructure-operations/compose.yaml up -d --no-build --pull never --wait --wait-timeout 60 api
API_ID=$(docker --context desktop-linux compose -p kan27-ops-capstone -f kan27-infrastructure-operations/compose.yaml ps -q api)
docker --context desktop-linux inspect "$API_ID"
# PROBE was a temporary standard-library inspection script, described below.
docker --context desktop-linux exec "$API_ID" python -c "$PROBE"
docker --context desktop-linux network inspect kan27-ops-capstone_default
docker --context desktop-linux volume inspect kan27-ops-capstone_counter-data
docker --context desktop-linux logs --tail 30 "$API_ID"
```

The startup command had a 90-second outer deadline and Compose's 60-second health
wait. The in-container probe had a 15-second outer deadline and three-second HTTP
timeouts. It read effective IDs, `/proc/1/cmdline`, selected `/proc/1/status`
fields, `/data` and state-file ownership/modes, persisted JSON and marker absence;
it issued only GET `/health` and GET `/counter`. It did not register or send
signals, change state, create markers, or call POST. Temporary harnesses and
inventories were outside the repository; probe variable setup is not a standalone
deployment instruction.

| Observed resource | Identity |
| --- | --- |
| Container `kan27-ops-capstone-api-1` | `de210014fc17ded9ae5018377dca47cfcae6b59946b13263f59c017b076f4df5` |
| Network `kan27-ops-capstone_default` | `94b448eb3aa674d28d7214aa84eba3c7a9b459bd0cbbec95a4e0de3ff2001ca8` |
| Named volume | `kan27-ops-capstone_counter-data`, created `2026-12-28T20:50:16Z`; Docker's local volume name is its resource identifier |

The container started at `20:50:16.580937583Z`. Python 3.12.16 was PID 1 with
command `python app.py serve`; its real/effective/saved/filesystem UID and GID
were all 10001. The probe's effective UID/GID were also 10001. `/data` was owned
by 10001:10001 with mode 0700; `/data/counter.json` had the same owner and mode
0600, containing `{"counter": 0}`. This confirms writable fresh-volume ownership
and initialization for this run, without a privileged runtime repair step.

GET `/health` returned 200 `{"status": "healthy"}`; GET `/counter` returned 200
`{"counter": 0}`. Docker reported healthy with failing streak 0; the recorded
healthcheck ran from `20:50:21.581929211Z` to `20:50:21.928590461Z`, exit 0.
Logs showed startup and successful GETs. RestartCount remained 0 and no unhealthy
marker existed. No persistent increment or recovery experiment was performed.

Inspected runtime settings: restart `on-failure` with maximum retry count 3;
NanoCpus 500000000 (0.5 CPU); Memory and MemorySwap each 134217728 bytes (128 MiB
memory and 128 MiB combined memory-plus-swap); PidsLimit 32; CapDrop `["ALL"]`;
SecurityOpt `["no-new-privileges:true"]`; Privileged false; empty port bindings
and published-port map. PID 1 reported zero effective capabilities and
NoNewPrivs 1. Healthcheck configuration was Python `app.py healthcheck`, interval
5s, timeout 3s, start period 5s, retries 3. The sole mount was the dedicated
read/write named volume at `/data`; the sole attached network was the internal
project network, whose only member was this container.

Resource settings are inspected configuration, not measured CPU/memory/PIDs
enforcement or restart behavior. The healthcheck's successful execution and
process identity/permissions are observed behavior. No resource-pressure test,
HTTP error matrix, corrupt-state container test, marker, signals, persistence
across recreation, failure recovery, shutdown, or cleanup was attempted.

Post-start inventory contained 8 containers, 17 tagged image entries, 6 networks,
and 5 volumes. Every preflight container's selected lifecycle metadata, previous
volume metadata, existing network metadata, and image tag/ID pair was unchanged.
The only additions were the expected KAN-27 container, network, and volume.
KAN-21 through KAN-26 preserved resources remained present; unrelated volume
contents and application health were not inspected. KAN-27 remains running and
healthy for subsequent review. No resources were removed.

## Phase 4A — controlled counter writes passed

Observed December 28, 2026 UTC, completing at `21:37:22.081529+00:00`.
Repository/branch/HEAD and Git scope matched Phase 3C. Docker context was
`desktop-linux`, Engine responded, and Desktop reported running. No build,
restart, recreation, marker, signal, or deletion was performed.

Fresh preflight matched the Phase 3C inventory for all containers' selected
lifecycle metadata, volume metadata, image tag/ID pairs, and non-default network
metadata. The default bridge startup exception was permitted by the comparison;
no bridge repair was attempted. Counts before and after were 8 containers,
17 tagged image entries, 6 networks, and 5 volumes.

The exact target was `kan27-ops-capstone-api-1`, ID
`de210014fc17ded9ae5018377dca47cfcae6b59946b13263f59c017b076f4df5`.
Its sole mounted volume was `kan27-ops-capstone_counter-data` at `/data`.
That volume's name, creation time `2026-12-28T20:50:16Z`, driver, labels and options
matched Phase 3C; local Docker volumes have names rather than separate immutable
IDs. Container start time remained `2026-12-28T20:50:16.580937583Z`, RestartCount 0,
and Docker health healthy. Initial GET `/counter` returned HTTP 200 with
`{"counter": 0}`; the state file contained exactly `{"counter": 0}` plus a newline.
The preflight gate required this initial value before permitting writes.

Actual command forms, executed from the repository root:

```bash
docker context show
docker --context desktop-linux info --format '{{.ServerVersion}}'
docker desktop status
# Read-only container/image/network/volume inventory and per-resource inspect.
docker --context desktop-linux inspect "$API_ID"
docker --context desktop-linux exec "$API_ID" python -c "$PROBE"
docker --context desktop-linux exec "$API_ID" python -c "$INCREMENTS"
docker --context desktop-linux exec "$API_ID" python -c "$PROBE"
docker --context desktop-linux inspect "$API_ID"
# Repeat the same inventory and compare selected metadata with fresh preflight.
```

`API_ID` was the exact verified container ID above. The temporary harness supplied
`PROBE` and `INCREMENTS` as the following Python source strings, respectively.
These document the completed test; **do not replay the increment program** without
new authorization. It expects a starting value of 0 and would send a write before
rejecting an unexpected response. There were no automatic retries.

```python
import http.client,json,os,pathlib,stat
p=pathlib.Path('/data/counter.json');s=p.stat()
result={'state_raw':p.read_text(),'uid':s.st_uid,'gid':s.st_gid,'mode':oct(stat.S_IMODE(s.st_mode))}
for endpoint in ('/counter','/health'):
 c=http.client.HTTPConnection('127.0.0.1',8000,timeout=3)
 try:
  c.request('GET',endpoint);r=c.getresponse();result[endpoint]={'status':r.status,'json':json.loads(r.read())}
 finally:c.close()
print(json.dumps(result))
```

```python
import datetime,http.client,json
for expected in (1,2,3):
 c=http.client.HTTPConnection('127.0.0.1',8000,timeout=3)
 try:
  c.request('POST','/increment',body=b'',headers={'Content-Length':'0'})
  r=c.getresponse();raw=r.read();payload=json.loads(raw)
  record={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'POST','path':'/increment','body_bytes':0,'status':r.status,'json':payload}
  print(json.dumps(record),flush=True)
  if r.status!=200 or payload!={'counter':expected}:raise SystemExit('Unexpected response; no further increments')
 finally:c.close()
```

The probes had 15-second outer timeouts and three-second per-request timeouts;
the single increment invocation had a 20-second outer timeout. Exactly three
sequential POST requests were sent, each with an empty byte body and explicit
`Content-Length: 0`, through the existing container's loopback interface.

| Request | Response UTC | HTTP status | Observed JSON |
| --- | --- | --- | --- |
| First POST `/increment` | `21:37:21.322726+00:00` | 200 | `{"counter": 1}` |
| Second POST `/increment` | `21:37:21.324356+00:00` | 200 | `{"counter": 2}` |
| Third POST `/increment` | `21:37:21.325546+00:00` | 200 | `{"counter": 3}` |

Final GET `/counter` returned HTTP 200 `{"counter": 3}`. Reading
`/data/counter.json` independently returned exactly `{"counter": 3}` plus a
newline. Initial and final file ownership were UID/GID 10001:10001 with mode
0600. Final GET `/health` returned HTTP 200 `{"status": "healthy"}`. Docker health
remained healthy, RestartCount remained 0, container ID/start time were unchanged,
and the same named volume remained attached.

All selected inventory metadata and prior image tag/ID pairs matched fresh
preflight, apart from the explicitly permitted default-bridge comparison
exception. KAN-21 through KAN-26 preserved resources remained present; unrelated
volume contents and workload health were not inspected. No discrepancy occurred.
Only the application-mediated KAN-27 counter data was changed.

This verifies successful writes and readback within the running container and
its mounted volume. It does not establish persistence across recreation/restart,
crash durability, unhealthy behavior, recovery, concurrent writers, or exactly-once
POST semantics. Those acceptance scenarios remain pending separate approval.

## Phase 4B — controlled recreation preserved counter state

Completed December 28, 2026 at `22:54:59.645308+00:00`. Repository, feature
branch, HEAD and Git scope matched the approved state. Docker context was
`desktop-linux`, Engine responded and Desktop reported running. Preflight
matched Phase 4A for selected container lifecycle metadata, named volume
metadata, image tag/ID pairs and non-default network metadata. The documented
default-bridge startup exception was permitted; no restoration was attempted.
The existing image matched its expected Phase 3A ID and was not rebuilt/pulled.

Preflight GET `/counter` was HTTP 200 `{"counter": 3}`; GET `/health` was HTTP
200 `{"status": "healthy"}`. The mounted state file contained exactly
`{"counter": 3}` plus a newline, owned by 10001:10001 with mode 0600. The old
container matched Phase 4A and was running/healthy with RestartCount 0.

After inspecting the single-service Compose configuration and exact project
labels, mount, volume metadata, and network membership, exactly one explicit
recreation command was executed from the repository root:

```bash
docker --context desktop-linux compose -p kan27-ops-capstone -f kan27-infrastructure-operations/compose.yaml up -d --no-deps --force-recreate --no-build --pull never --wait --wait-timeout 60 api
```

The command had a 90-second outer timeout and a 60-second readiness wait. Compose
reported only `kan27-ops-capstone-api-1` being recreated, started and healthy.
There was no retry, separate down command, network/volume deletion, or failure
injection. Compose replaced the old service container as explicitly authorized;
this is recreation, not an automatic restart of the same container.

| Observation | Before recreation | After recreation |
| --- | --- | --- |
| Container ID | `de210014fc17ded9ae5018377dca47cfcae6b59946b13263f59c017b076f4df5` | `70a2d402f85348ae951da532fe5f0a2c9e8823e0d3886f1479e1356cd81f0787` |
| Created UTC | `2026-12-28T20:50:16.553057083Z` | `2026-12-28T22:54:52.430442793Z` |
| Started UTC | `2026-12-28T20:50:16.580937583Z` | `2026-12-28T22:54:52.57966921Z` |
| RestartCount | 0 | 0 (new container) |
| Docker health | healthy | healthy, failing streak 0 |
| GET `/counter` | HTTP 200, `{"counter": 3}` | HTTP 200, `{"counter": 3}` |
| State file | `{"counter": 3}` plus newline | Byte-for-byte identical |
| State ownership/mode | 10001:10001 / 0600 | 10001:10001 / 0600 |
| GET `/health` | HTTP 200, healthy JSON | HTTP 200, healthy JSON |

Volume `kan27-ops-capstone_counter-data` retained its name, creation timestamp
`2026-12-28T20:50:16Z`, local driver, labels and options. The same read/write
volume remained the sole mount at `/data`. Local volume identity is represented
by this name and metadata rather than a separate immutable volume ID.
Network `kan27-ops-capstone_default` retained ID
`94b448eb3aa674d28d7214aa84eba3c7a9b459bd0cbbec95a4e0de3ff2001ca8` and
`Internal=true`; its sole membership changed from the old container to the new.

Before and after recreation, exact container-ID `docker inspect` and bounded
`docker exec "$API_ID" python -c "$PROBE"` checks were performed using
`--context desktop-linux`. The read-only standard-library probe inspected the
state file, `/proc/1/cmdline`, selected `/proc/1/status` fields, effective IDs,
and the two GET endpoints with three-second HTTP timeouts and a 15-second outer
command deadline. It sent no POST or signals and created no marker. The new
container runs `python app.py serve` as PID 1; all reported PID 1 UID/GID fields
and the probe's effective UID/GID were 10001. PID 1 reported zero effective
capabilities and NoNewPrivs 1. The new successful healthcheck ran from
`22:54:57.583970212Z` to `22:54:58.053127754Z`, exit 0.

Inspection confirmed the recreated service retains `on-failure:3`, NanoCpus
500000000 (0.5 CPU), Memory and MemorySwap each 134217728 bytes, PidsLimit 32,
CapDrop `["ALL"]`, `no-new-privileges:true`, Privileged false, no published ports,
and only the dedicated internal Compose network. These are configuration and
process-identity observations; limit enforcement and automatic recovery were
not stress-tested.

Final inventory remained 8 containers, 17 tagged image entries, 6 networks, and
5 volumes. Only the KAN-27 API container identity changed. All previous unrelated
container identities/selected lifecycle metadata, all volume metadata, image
tag/ID pairs and unrelated network metadata were unchanged. The KAN-27 network
retained all compared metadata except its expected container membership change.
KAN-21 through KAN-26 preserved resources remained present; no unrelated volume
contents or application health were inspected. No discrepancy or repair occurred.

This run demonstrates counter persistence across one controlled container
recreation using the existing named volume. It does not prove automatic process
restart recovery, crash/power-loss durability, repeated recreation behavior,
unhealthy-state behavior, or persistence following deletion of the volume. No
counter increments, deliberate signals, resource-pressure tests or cleanup were
performed. The new container remains running and healthy for review.

## Phase 5A — unhealthy while running; healthy state restored

Observed December 28, 2026 UTC. Git repository, feature branch, HEAD and scope
matched the approved baseline. Context was `desktop-linux`, Engine responded
and Desktop reported running. Preflight matched Phase 4B for selected container
lifecycle metadata, named volume metadata, image tag/ID pairs and non-default
network metadata. The documented default-bridge startup exception was permitted;
no bridge changes or restoration were attempted.

The target ID was
`70a2d402f85348ae951da532fe5f0a2c9e8823e0d3886f1479e1356cd81f0787`,
name `kan27-ops-capstone-api-1`. Its sole mount remained the same named volume
`kan27-ops-capstone_counter-data` at `/data`; compared creation/driver/label/options
metadata matched Phase 4B. Initially the container was running and Docker healthy,
RestartCount 0. PID 1 command was `python app.py serve`; its proc start tick value
was 750745 and Engine-reported host PID was 26507. These are run-specific
observations, not identifiers to hardcode into future commands.

Initial GET `/health` returned HTTP 200 `{"status": "healthy"}`; GET `/counter`
returned HTTP 200 `{"counter": 3}`. State bytes were exactly `{"counter": 3}` plus
a newline; ownership was 10001:10001 and mode 0600. The marker was absent.

After checking the exact owned container ID, the actual marker commands were:

```bash
# API_ID was verified against the full Phase 4B container ID before either call.
docker --context desktop-linux exec "$API_ID" python app.py mark-unhealthy
docker --context desktop-linux exec "$API_ID" python app.py mark-healthy
```

These were separate operations, not executed back-to-back: the unhealthy HTTP,
state and Docker transition checks below completed before marker restoration.
No direct file-deletion command, HTTP health-toggle route or signal was used.

The first command was initiated at `23:00:50.476112+00:00` and returned
`{"marker": "present"}`. An in-container GET probe returned HTTP 503
`{"status": "unhealthy", "reason": "lab marker"}`; GET `/counter` still returned
HTTP 200 `{"counter": 3}`, with the same saved state bytes, owner and mode. PID 1
command/start ticks remained unchanged. Bounded Docker inspection observed
unhealthy at `23:01:03.666112+00:00`, failing streak 3, after 12.369 seconds of
polling. The recorded failing healthchecks started at `23:00:51.856763710Z`,
`23:00:57.356562296Z`, and `23:01:02.846682631Z`, each with exit 1.

Only after those checks passed, the restore command was initiated at
`23:01:03.669302+00:00` and returned `{"marker": "absent"}`. The next in-container
GET `/health` returned HTTP 200 `{"status": "healthy"}`. Docker healthy was
observed at `23:01:10.681457+00:00`, failing streak 0, after 6.2 seconds of
restoration polling; the successful healthcheck started at
`23:01:08.294772092Z`, exit 0. These are sampled single-run timings measured
from the polling loops, not guaranteed health transition times.

Each transition had a 45-second monotonic deadline, with approximately two-second
poll spacing and bounded inspect calls. Checks asserted running state, unchanged
container ID/start time/host PID and RestartCount 0 throughout polling. The
read-only probe used `docker --context desktop-linux exec "$API_ID" python -c
"$PROBE"`, with a 15-second outer deadline and three-second HTTP timeouts. It
read `/data/counter.json`, ownership/mode, `/proc/1/cmdline`, PID 1 start ticks,
marker existence and the two GET responses. It sent no POST or signals.

After restoration, marker absence was confirmed; GET `/counter` and state file
still showed counter 3, with byte-for-byte identical contents, ownership
10001:10001 and mode 0600. PID 1 start ticks, host PID, container ID and start
time were unchanged. RestartCount remained 0 during both transitions. This run
demonstrates that failed healthchecks changed health status without causing an
`on-failure` restart while the main process stayed alive.

Post-test inventory matched fresh preflight for all selected container lifecycle
metadata, volume metadata, prior image tag/ID pairs and named network metadata.
Counts stayed 8 containers, 17 tagged image entries, 6 networks and 5 volumes;
no resources were added or removed. KAN-21 through KAN-26 preserved resources
remained present; unrelated volume contents and application health were not
inspected. No unexpected behavior occurred. KAN-27 was explicitly restored to
healthy, with no marker left behind.

Only the container-local marker was created and removed. Counter increments,
recreation, image changes, process-exit signals, resource-pressure tests, cleanup
and automatic process restart recovery were not performed in this phase. Failure
recovery and other pending acceptance scenarios require separate approval.

## Phase 5B — automatic restart evidence reconciled in Phase 5C

This section records the completed December 28, 2026 test from retained evidence;
Phase 5C did not rerun it. Current read-only preflight confirmed the same container
running/healthy, RestartCount 1, counter 3, marker absent, unchanged volume
metadata, and preserved prior lab resource identities/selected metadata.

Reviewed retained artifacts: `initial.json`, `signal-command.json`, `sender.json`,
`observer.json`, `poll.json`, both `events.jsonl` and `events-confirmed.jsonl`,
`events.stderr`, `application.log`, `probe.py`, `results.json`, `baseline.json`,
and `final-inventory.json` under `/tmp/kan27-phase5b/`. These are temporary local
evidence, not repository files. The two event captures were byte-for-byte equal,
observer stderr was empty, and command/sender/results records agreed. Their
contents were reviewed rather than relying only on the prior session summary.

### Preflight and the single signal

The exact target was the Phase 4B/5A container
`70a2d402f85348ae951da532fe5f0a2c9e8823e0d3886f1479e1356cd81f0787`.
Before injection it was running and Docker healthy, with RestartCount 0,
host PID 26507 and PID 1 start ticks 750745. PID 1 command was
`python app.py serve`; its caught-signal mask included Linux SIGUSR1, and source
review confirmed that the registered handler raises `SystemExit(42)`. The PID
namespace was private, policy was `on-failure` with maximum retry count 3, and
the pre-signal process age exceeded ten seconds.

GET `/health` returned HTTP 200 `{"status": "healthy"}` and GET `/counter`
returned HTTP 200 `{"counter": 3}`. State bytes were exactly `{"counter": 3}` plus
a newline, owner 10001:10001, mode 0600. The unhealthy marker was absent. The
dedicated named volume and prior selected resource metadata matched Phase 5A.

A bounded container-filtered Docker event observer was launched before injection,
covering `2026-12-28T23:29:11.482530+00:00` through
`2026-12-28T23:30:11.482530+00:00`, filtering `die`, `start`, and `restart`.
The retained sender records exactly one invocation, initiated at
`2026-12-28T23:29:11.801564+00:00`, of this command:

```bash
docker --context desktop-linux exec 70a2d402f85348ae951da532fe5f0a2c9e8823e0d3886f1479e1356cd81f0787 python -c 'import os,signal; assert os.getpid()!=1; os.kill(1,signal.SIGUSR1)'
```

This is historical evidence, not a command to replay without new approval. The
sender CLI exited 0 with empty stdout/stderr. Its CLI exit is distinct from the
API main-process exit. No second signal, manual restart, recreation, SIGKILL or
SIGTERM experiment was performed.

### Recorded exit and recovery

| Evidence | Observed UTC timestamp | Result |
| --- | --- | --- |
| Docker `die` event for the exact target | `2026-12-28T23:29:12.024969344Z` | Actor attribute `exitCode=42` |
| Inspect snapshot | `2026-12-28T23:29:12.034629+00:00` | Status restarting, RestartCount 1, host PID 0, exit-code snapshot 42 |
| New process StartedAt | `2026-12-28T23:29:12.087209177Z` | Same container, new main process |
| Docker `start` event for the exact target | `2026-12-28T23:29:12.143705594Z` | Subsequent start, without a manual restart command |
| First healthy poll | `2026-12-28T23:29:18.354143+00:00` | Running, Docker healthy, RestartCount 1, host PID 33665 |
| Read-only reconciliation completion | `2026-12-28T23:30:43.798012+00:00` | Healthy HTTP/JSON, saved state, identities and preservation verified |

Healthy status was sampled about 6.553 seconds after the signal invocation,
within the planned 60-second recovery window. Application logs recorded startup
and HTTP 200 health/counter GETs, including those at approximately 23:29:18 UTC.
Later retained read-only probe results explicitly confirmed healthy JSON and
counter 3. The event exit code, not the later running-state ExitCode snapshot of
0, is the evidence for the previous process's exit 42. There was no separate
`restart` event in the filtered capture; `die`/`start`, RestartCount and process
identity changes support the automatic-restart conclusion.

The container ID stayed unchanged; RestartCount changed 0 to 1, host PID changed
26507 to 33665, and PID 1 start ticks changed 750745 to 956694. The recovered
process still ran `python app.py serve`. GET `/health` returned HTTP 200
`{"status": "healthy"}` and GET `/counter` returned HTTP 200 `{"counter": 3}`.
State bytes were unchanged, ownership stayed 10001:10001, mode stayed 0600, and
the marker remained absent. Phase 5C's fresh read-only checks still found these
same process, health, restart-count, file and volume observations.

### Resource comparison and harness limitations

Volume `kan27-ops-capstone_counter-data` retained its name, creation timestamp
`2026-12-28T20:50:16Z`, local driver, labels and options, and remained mounted at
`/data`. Image tag/ID pairs were unchanged, including the KAN-27 image ID recorded
in Phase 3A. Network `kan27-ops-capstone_default` retained ID
`94b448eb3aa674d28d7214aa84eba3c7a9b459bd0cbbec95a4e0de3ff2001ca8`, its other
compared metadata, and membership of the same container. Its container endpoint
ID and MAC address changed during restart; these endpoint changes are distinct
from replacement of the network itself. No causal claim beyond this observed
restart window is made about endpoint allocation internals.

All unrelated container identities/selected lifecycle metadata, all volume
metadata and image tag/ID pairs, and unrelated network metadata matched the
preflight inventory. Counts remained 8 containers, 17 tagged image entries,
6 networks and 5 volumes. Prior KAN-21 through KAN-26 resources were preserved;
their volume contents and application health were not inspected.

After polling had already recorded healthy recovery, the local harness
incorrectly reapplied its ten-second **pre-injection** process-age guard to the
newly started process. That assertion stopped the harness; it was not an API
failure. The prior session output recorded the assertion; a traceback file is
not retained in the evidence directory. The reviewed harness source and retained
results describe the misplaced guard. Subsequent work collected only read-only
events, health/state/process and resource evidence, without repeating the signal.
An initial preservation comparison also stopped on changed project endpoint
metadata; inspection isolated the changes to EndpointID/MacAddress, with the
network identity and unrelated resources unchanged.

The records support one controlled invocation and one exit-42/start sequence;
they are not an independent OS signal audit. Polling gives sampled transition
times, not universal recovery guarantees. The original event observer had a
fixed end time and required no signal to stop it. This run demonstrates one
policy-driven recovery with preserved state, not exhausted-retry behavior,
daemon reboot recovery, forced-kill/power-loss durability, or broader platform
and security acceptance. Temporary evidence may not survive system cleanup;
the essential observations are preserved here without copying private metadata.

## Acceptance plan — remaining scenarios pending

Use [README commands](README.md) only after separate runtime authorization. Record
actual outputs and limitations in the empty fields; expected results are not
observations. Stop on resource conflicts or unexpected behavior.

| Acceptance check | Planned command/method | Expected outcome | Actual observation |
| --- | --- | --- | --- |
| Baseline preservation | Read-only context, container/image/network/volume inventories and project labels | Namespace unused or known ownership; KAN-21..26 resources preserved; default-bridge difference reviewed | Phase 3C fresh baseline accepted startup bridge exception; all prior selected metadata preserved after startup. |
| Configuration/build | config, bounded build, image inspect | One non-root API; intended image/platform, resource flags, internal default network, no ports/external mounts | Phase 3A build passed; Phase 3C reused exact image without rebuilding and inspected runtime settings. |
| Startup/state ownership | up with 60-second wait; inspect plus owned-container stat | healthy, UID/GID 10001, /data owner 10001 mode 0700; named volume correct | Passed Phase 3C; PID 1 Python, IDs 10001, /data 0700 and state 0600, correct dedicated volume. |
| Fresh state | GET /health and /counter | 200 healthy and counter 0 only on new volume | Passed Phase 3C: both HTTP 200, healthy JSON and initial counter 0. |
| Increment/persist | Bodyless POST /increment, GET /counter, inspect JSON | 200, N+1 consistently saved; state mode 0600 | Passed Phase 4A: exactly three HTTP 200 responses, 0 → 1 → 2 → 3; GET and mounted state agree; owner 10001:10001, mode 0600. Recreation persistence passed Phase 4B; one process-restart persistence test passed Phase 5B. |
| HTTP errors | Unknown path, GET /increment, POST /counter, PUT/DELETE known routes, nonempty/duplicate-length POST | JSON 404/405 with Allow, or 400 as appropriate; no increment on invalid input | |
| Recreation | record ID/value, force-recreate api | New ID, same named volume and counter, healthy | Passed Phase 4B: new ID, same volume/network, counter 3 and state bytes preserved, healthy, new RestartCount 0. |
| Mark unhealthy | verified service exec mark-unhealthy; HTTP probe and bounded health poll | /health 503, Docker unhealthy, process running, same ID and RestartCount; counter usable | Passed Phase 5A: JSON 503, Docker unhealthy/failing streak 3; same running process/container, RestartCount 0, counter/state 3. |
| Restore health | verified service exec mark-healthy, bounded probes | /health 200 and Docker healthy, unchanged counter | Passed Phase 5A: marker absent, JSON 200 and Docker healthy, same container/process and RestartCount 0; state bytes unchanged. |
| Nonzero process exit | exact target/policy/volume/PID/handler checks; bounded events; one SIGUSR1 | main-process exit 42, restart count increases, same ID; sender CLI recorded separately | Passed Phase 5B, reconciled Phase 5C: sender CLI 0, die exit 42 then start; same container, RestartCount 0 → 1, new host PID/start ticks. |
| Post-restart state | GET health/counter; inspect | healthy within 60 seconds; same persisted value; no stale marker | Passed Phase 5B/5C: first healthy poll about 6.553s after signal, HTTP 200 healthy/counter 3, identical state bytes/permissions, marker absent. Harness limitation documented above. |
| Resources/privileges | inspect CPU/memory/PIDs/caps/networks/mounts | 0.5 CPU, 128 MiB, non-root, no privileges/host ports/unrelated attachment | Phase 3C configured limits/mount/network verified; zero effective capabilities and NoNewPrivs 1 observed; resource-limit enforcement unmeasured. |
| Graceful shutdown | scoped stop; inspect before removal | exited 0, OOMKilled=false; no claim that this is the failure test | |
| Scoped cleanup | verify membership, down without deletion flags | project container/network removed, image/volume retained; unrelated inventories unchanged | |
| Post-down reuse | later separately approved up and GET counter | saved value restored, not reinitialized; cleanup again retains data | |

Timing plan: outer build deadline 600 seconds; startup 90 seconds including
Compose wait 60; unhealthy/healthy observation 45 seconds each; recovery 60 seconds;
stop/down 30/45 seconds outer bounds. Do not wait indefinitely, disable health,
remove state, alter restart policy or retry failures automatically. Signals and
health controls apply only to the verified owned KAN-27 container.

### Evidence index and remaining collection

Completed environment, image, baseline, startup, ownership, HTTP, recreation,
marker and automatic-restart observations are recorded in the phase sections
above. The acceptance matrix identifies coverage and remaining scenarios.
For separately approved shutdown/cleanup/post-down work, record UTC timestamps,
commands, graceful exit/OOM/error fields, retained volume/image identities,
counter readback and final inventory differences. Blank acceptance cells remain
pending; the historical phase snapshots do not supersede later observations.

## Persistence/security limitations to retain in the report

Health tests schema/readability, not disk writability. An increment may commit
before a response/write-durability error; POST retry is not exactly-once.
Corrupt/oversized state is never silently reset. Concurrent writers and broader
failure behavior remain untested. Fresh-volume ownership passed Phase 3C, one
volume-preserving recreation passed Phase 4B, and one controlled process restart
preserved state in Phase 5B. A marker is writable-layer state,
not persistent counter data; same-container restart does not remove it.

SIGUSR1 is an intentional exception-style process exit, not a forced kill or
power-loss test. Unhealthy status alone does not trigger the restart policy.
Kernel OOM, exhausted retry budgets, disk-full/read-only errors, container-level corrupt state,
concurrent writers, authentication, TLS, security scanning, other platforms,
resource pressure and full crash durability remain untested. Intentional OOM,
volume deletion, or repair of unrelated resources are not authorized.

During the initial implementation phase, no Docker resource creation/deletion/modification, UTM access, earlier-lab edits,
Git staging, commits, pushes, PRs, Jira actions or Git configuration changes
occurred. Root `.DS_Store` remained untouched, including during Phase 3C.
