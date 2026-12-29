# KAN-27 — Docker infrastructure operations capstone

**Controlled runtime validation completed on Docker Desktop ARM64.**
See [recorded evidence and pending acceptance checks](VALIDATION.md). Further
runtime work requires separate approval; these results do not establish
production readiness or compatibility with other platforms.

Verified in the documented sessions:

- Successful image build and non-root Python PID 1 running as UID/GID 10001.
- Dedicated Compose project, internal network and named volume; prior lab
  resource identities and selected metadata preserved.
- Counter increments from 0 to 3, then counter/state preservation across one
  container recreation using the same named volume.
- HTTP 503 and Docker unhealthy while the process stayed running with no restart;
  HTTP 200 and Docker healthy restored after removing the local marker.
- One SIGUSR1-triggered exit 42 followed by automatic restart, RestartCount
  0 to 1, and preserved counter 3 and state-file permissions.
- Runtime configuration inspection for limits, dropped capabilities,
  no-new-privileges and no published ports; enforcement under load was not tested.

The [limitations](#cleanup-and-limitations) distinguish these observations from
pending tests and broader security questions.

## Architecture

This dedicated standard-library Python HTTP API consolidates earlier learning
ideas without importing or modifying earlier labs. One foreground process runs
as UID/GID 10001 and listens on container interface `0.0.0.0:8000`.

```text
project-scoped Python HTTP probe -> api:8000 -> single-writer counter API
                                              | /data/counter.json
                                              v
                                  dedicated Compose named volume

container-local marker -> health 503, process stays running
SIGUSR1 -> main process exits 42 -> bounded Docker restart policy
SIGTERM/SIGINT -> graceful exit 0
```

Compose project `kan27-ops-capstone` owns one `api` service, image
`kan27-ops-api:v1`, default network `kan27-ops-capstone_default`, and volume
`kan27-ops-capstone_counter-data`. There are no published host ports, host mounts,
external networks/volumes, or fixed container names. The default network is
`internal: true` to restrict external connectivity; it is not an authentication
or complete host-security boundary. No previous lab resources are attached.

| Request | Implemented contract; validation coverage described below |
| --- | --- |
| GET `/health` | 200 `{"status":"healthy"}` when state validates and no marker exists; marker produces 503 `{"status":"unhealthy","reason":"lab marker"}` |
| GET `/counter` | 200 `{"counter": N}` |
| POST `/increment` | Bodyless request: persist N+1, then return 200 `{"counter": N+1}` |
| POST `/increment` with Content-Length other than one zero value, duplicate lengths, or Transfer-Encoding | 400 JSON error; connection closes |
| Known route, unsupported method | 405 JSON error with Allow header |
| Unknown path (including query-string variants) | 404 JSON error |
| HEAD `/health` or `/counter` | Same status/headers as GET, no body |
| Counter exhaustion | POST returns 409; no wrap/reset |

GET health/counter, three bodyless increments, and marker-driven health failures
were verified in the container. The full HTTP error-response matrix, HEAD and
counter exhaustion remain untested in the container. Phase 2B records separate
host-Python regression checks for malformed state and selected 400/404/405 cases.

Unimplemented method handling is converted from BaseHTTPRequestHandler's usual
501 to 405 on known routes or 404 on unknown paths. There is no HTTP route to
change health controls or exit the process. Request sockets have a five-second
timeout; this is a small single-process lab, not a production HTTP server.

## Persistence and error behavior

State is JSON with exactly one `counter` key, an integer from 0 to 2^63-1
(booleans excluded). State reads are limited to 4096 bytes. Missing state at
startup initializes zero only; malformed, wrong-schema, oversized, or unreadable
state is logged and causes startup exit 1 without resetting it. Missing/unusable
state during a request returns 503, not automatic reinitialization. Health checks
validate readability/schema, not available space or successful writes.

Writes create a mode-0600 temporary file in `/data`, flush/fsync it, atomically
replace the state file, then fsync the directory. Fresh-volume startup verified
`/data` ownership as 10001:10001 with mode 0700, and the initialized state file
with the same owner and mode 0600. The Dockerfile prepares the image directory's
ownership; no privileged runtime repair helper is used. Do not assume an existing
incompatible volume will be repaired automatically.

One writer only: no replicas, concurrent writers, file locks, transactions,
backups, or exactly-once semantics. Failures after replacement or lost responses
can leave a committed increment without confirmation; inspect the counter before
retrying POST. Interrupted writes can leave temporary files. Atomic replacement
and fsync reduce torn writes, not every power-loss/storage failure. Do not delete
suspected corrupt state or temporary evidence automatically.

## Health is different from process recovery

`/tmp/kan27-unhealthy` is a container-local regular marker, separate from `/data`.
It does not change counter data. The CLI helper creates it exclusively with mode
0600 or removes it; an unexpected non-regular marker is an error requiring review.
The Python healthcheck calls local `/health`, checking status and JSON with a
two-second socket timeout; Compose bounds it to three seconds every five seconds,
with a five-second start period and three retries.

While the marker exists, only `/health` deliberately fails: counter routes still
operate if state is valid. The API stays running, and `on-failure:3` does **not**
restart a process simply because its Docker health is unhealthy. The marker
survives stop/start or automatic restart of the same container, but recreation
removes the writable-layer marker. It is never stored in the named volume.
Clear the marker and verify healthy status before the separate process-exit test.

The app registers SIGUSR1 to exit 42 and SIGTERM/SIGINT to exit 0, closing the
server socket. `on-failure:3` permits bounded retries after nonzero process exits;
it is not continuous application supervision or a daemon-reboot recovery promise.
Signal-driven exit unwinds Python code and is not a SIGKILL/power-loss durability
test. In-flight requests may not finish. Capture die/start events before injection,
since inspection after restart may no longer retain the prior main-process exit.

## Resource and image safeguards

Version-specific `python:3.12.16-slim-bookworm`, no external Python packages,
root-owned application files, runtime UID/GID 10001, dropped capabilities and
no-new-privileges. Compose sets `cpus: 0.5`, `mem_limit: 128m`, matching total
memory+swap limit, and PIDs limit 32. The swap/PIDs settings are additional
conservative safeguards; no intentional OOM or stress workload is included.
A CPU quota is not core reservation; a memory cap is not a safe allocation target.
The base tag remains mutable and unscanned. The resolved base digest and ARM64
image identity are recorded in [VALIDATION.md](VALIDATION.md); future builds may
resolve a different image.

## Commands for an approved runtime session

These are operational references, not a transcript to replay. Some procedures
were validated; shutdown, cleanup and post-down reuse remain pending. Consult
[VALIDATION.md](VALIDATION.md) for coverage and obtain approval before additional
writes, recreations, health controls, signals or cleanup.

Run from the repository root, after checking context, project labels, proposed
names, existing workload pressure, and image/volume ownership. Stop on unexplained
collisions. Preserve all prior lab resources, data, `.DS_Store`, stashes/backups.
The earlier default-bridge identity difference must be explicitly reviewed as
part of a fresh baseline; do not silently assume cached or changed IDs are safe.

```bash
dc() { docker --context desktop-linux compose -p kan27-ops-capstone -f kan27-infrastructure-operations/compose.yaml "$@"; }
# Read-only preflight/configuration:
docker --context desktop-linux compose ls --all
docker --context desktop-linux ps -a
docker --context desktop-linux image ls kan27-ops-api
docker --context desktop-linux network ls
docker --context desktop-linux volume ls
dc config --quiet
# After separate build/start approval, with outer command deadlines:
dc build api
dc up -d --no-build --pull never --wait --wait-timeout 60
dc ps --all
dc logs --no-color --tail 30 api
API_ID=$(dc ps --all --quiet api)
docker --context desktop-linux inspect "$API_ID" --format '{{.Id}} {{.State.Status}} {{json .State.Health}} {{.RestartCount}} {{json .Mounts}} {{json .HostConfig.RestartPolicy}} {{.HostConfig.NanoCpus}} {{.HostConfig.Memory}} {{json .HostConfig.PortBindings}}'
```

Project-scoped requests use the existing Python runtime, no downloads or host ports:

```bash
dc exec -T api python -c 'import http.client; c=http.client.HTTPConnection("api",8000,timeout=3); c.request("GET","/counter"); r=c.getresponse(); print(r.status,r.read().decode()); c.close()'
dc exec -T api python -c 'import http.client; c=http.client.HTTPConnection("api",8000,timeout=3); c.request("POST","/increment"); r=c.getresponse(); print(r.status,r.read().decode()); c.close()'
```

For acceptance, parse/assert status and JSON; printing alone is not a passing test.
Also test health, 404, 405/Allow, and rejected POST bodies. Capture the counter and
volume identity before/after a separately approved service recreation:

```bash
dc up -d --no-build --pull never --force-recreate --wait --wait-timeout 60 api
```

### Scoped unhealthy-state control

Only on the verified running KAN-27 service, with failure-test approval:

```bash
dc exec -T api python app.py mark-unhealthy
# Observe /health 503; poll Docker health at most 45 seconds.
dc ps --all
dc logs --no-color --tail 30 api
# Compare the exact ID and RestartCount: running, same ID/count expected.
dc exec -T api python app.py mark-healthy
# Observe /health 200 and healthy status within 45 seconds.
```

Marker helpers are idempotent for the expected regular marker. Unexpected types,
permissions or helper errors require stopping for inspection, not forced removal.

### Scoped nonzero-exit control

After restoring healthy status and at least ten seconds of running time, record
the exact ID, current counter, restart count, project labels, dedicated volume
and `on-failure:3` policy. Confirm `/proc/1/cmdline` is `python app.py serve`, the
PID namespace is private, and PID 1 catches SIGUSR1. Start a bounded event observer
filtered to that exact ID before the approved injection. Then:

```bash
# Changes only this exact verified container's main process; approval required.
docker --context desktop-linux exec "$API_ID" python -c 'import os,signal; assert os.getpid()!=1; os.kill(1,signal.SIGUSR1)'
```

Record sender CLI exit separately from the main-process exit. Expected evidence:
die event exit 42, automatic start, same container ID, increased RestartCount,
healthy HTTP response and unchanged counter within 60 seconds. Stop on unexpected
outcomes; do not change policy/state to manufacture success. No signal is sent
by the healthcheck or marker helper.

## Cleanup and limitations

After collecting evidence and approval, capture graceful exit separately, then
remove only the verified Compose project container/default network:

```bash
dc stop --timeout 10 api
docker --context desktop-linux inspect "$API_ID" --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}} {{json .State.Error}}'
dc down --timeout 10
```

Retain `kan27-ops-capstone_counter-data` and `kan27-ops-api:v1`. Do not use
`--volumes`, `--rmi`, `--remove-orphans`, prune, or broad cleanup. Verify project
ownership/membership before down and compare unrelated inventories afterward.
Counter persistence passed one controlled recreation and one automatic process
restart. Scoped cleanup and reuse after down have not been executed. State
deletion needs separate approval acknowledging data loss.

Not fully tested:

- CPU, memory, combined memory-plus-swap and PID enforcement under load; inspected
  configuration is not evidence of measured resource-limit enforcement.
- The full container HTTP error-response matrix, HEAD and counter exhaustion.
- Graceful SIGTERM/SIGINT shutdown behavior in this capstone, scoped cleanup,
  and post-down reuse.
- Restart retry exhaustion, daemon-reboot recovery and crash/power-loss durability.
- Concurrent writers, container-level corrupt-state/disk-error scenarios, other
  platforms, and a broader production security assessment or vulnerability scan.

The single-writer design, absence of authentication/TLS, mutable base and lack of
broader security testing limit this educational lab. No production readiness is
claimed. Prior-resource checks cover identities and selected metadata, not
unrelated application health or volume-content integrity.

- [Compose services](https://docs.docker.com/reference/compose-file/services/)
- [Docker restart policies](https://docs.docker.com/engine/containers/start-containers-automatically/)
