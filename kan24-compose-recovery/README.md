# KAN-24 — Compose persistence and service recovery

**Controlled runtime validation completed on December 28, 2026 (UTC).**
Health, counter initialization/increment, saved JSON, ownership, persistence
through recreation, one nonzero process failure with automatic recovery, and
graceful shutdown passed. The container/default network were removed; the named
volume and image remain. The earlier bridge identity change is an investigated,
acknowledged baseline exception. The timestamp harness issue and its temporary
correction are documented in the [validation record](VALIDATION.md).
Further runtime work requires approval.

## Architecture and API

This lab has its own [application](app.py), [Dockerfile](Dockerfile), and
[Compose configuration](compose.yaml). It does not import or build any earlier
lab application. Python's standard-library `HTTPServer` runs a single process
as UID/GID `10001:10001`, listening on `0.0.0.0:8000` inside the container.

```text
approved in-container Python HTTP client
    -> api:8000 -> single-process counter API
                       -> /data/counter.json
                       -> dedicated named volume
```

| Request | API contract (successful routes tested; error cases untested) |
| --- | --- |
| `GET /health` | 200, `{"status": "healthy"}` if persisted state is readable and valid |
| `GET /counter` | 200, `{"counter": N}` |
| `POST /increment` without a body | Save N+1, then return 200, `{"counter": N+1}` |
| Unknown GET/POST route | 404 JSON error |
| Invalid POST body framing | 400; connection closes |
| State read/write failure during requests | 503 JSON error and diagnostic log |

Project `kan24-counter-lab` has one service `api`, its own default bridge network
`kan24-counter-lab_default`, and volume
`kan24-counter-lab_counter-data` mounted at `/data`. There are no host-published
ports, external networks/volumes, host mounts, or fixed container names. The
network does not promise blocked internet egress. `EXPOSE` is documentation,
not host publication. The port has no authentication; do not publish it without
reviewing exposure.

## Persistence and explicit errors

The container writable layer disappears on removal. The named volume lives
independently and should retain the counter through container recreation and
ordinary Compose `down`/`up`. Persistence is not a backup.

On startup only, a missing state file initializes `{"counter": 0}`. Existing
malformed JSON, wrong schema, booleans, or negative values cause a logged startup
failure with nonzero exit; they are never silently replaced with zero. A missing
or invalid state file during requests returns 503 until investigated or repaired;
it is not reinitialized by a request. `/health` checks state readability/schema,
not available disk space or a successful write. A read-only/full volume could
therefore pass health and still reject increments.

Writes use a temporary file in `/data`, flush and `fsync`, then `os.replace`,
followed by directory `fsync`. Files are created with restrictive temporary-file
permissions. These steps reduce torn-write risk on the Linux filesystem; they do
not prove durability under every crash/storage failure. Failure after replacement
can return 503 even though the new value was installed. A killed process or lost
response can also leave an increment committed without client confirmation.
Inspect `/counter` before retrying; POST is not idempotent and there is no
exactly-once guarantee. SIGKILL may leave a `.counter-*` temporary file; do not
mistake it for authoritative state or automatically delete evidence.

A fresh empty Docker volume is expected to inherit `/data`'s image ownership
(UID/GID 10001, mode 0700) during initial population. This must be validated at
runtime. An existing volume with incompatible ownership fails rather than running
a root chown helper. Do not alter unrelated volumes to resolve permissions.

## Health checks versus recovery

The Dockerfile health check runs `python app.py --healthcheck`, which requests
local `/health` using `http.client` with a two-second timeout and validates the
status and JSON. No curl, pip package, or additional healthcheck container is
needed. Docker bounds it to three seconds, every five seconds, with a five-second
start period and five retries.

Compose uses `restart: on-failure:3` for bounded automatic retries after a
nonzero main-process exit. An **unhealthy but running** process is not restarted
by this policy. A manual stop/SIGTERM should exit 0 and is not the failure test.
The policy is not a supervisor for all failure modes and does not promise startup
on daemon reboot. Persistent startup corruption may exhaust the retry budget;
inspect logs/state and request approval before repair. SIGTERM uses a handler
and closes the server socket; a request interrupted during shutdown may not finish.

## Approved future session commands

The sequence below is for a separately approved repeat session. The completed
run is recorded in VALIDATION.md. Its named volume and image are intentionally
retained; verify provenance and the saved counter before reusing them. A retained
volume is expected to start at its saved value, not zero. Run from the repository root:

```bash
dc() { docker --context desktop-linux compose -p kan24-counter-lab -f kan24-compose-recovery/compose.yaml "$@"; }
# Read-only preflight: check names, project labels, images and prior lab baselines.
docker --context desktop-linux compose ls --all
docker --context desktop-linux ps -a
docker --context desktop-linux network ls
docker --context desktop-linux volume ls
docker --context desktop-linux image ls kan24-counter-api
dc config --quiet
```

Stop on project/resource collisions. An expected retained image or volume from a
later approved session needs provenance and state review; never silently reuse
unknown data or overwrite someone else's image tag. Capture non-sensitive baseline
IDs/states without inspecting protected workload contents.

After separate build/start approval, use outer build/pull deadlines as well:

```bash
dc build api
dc up -d --no-build --pull never --wait --wait-timeout 60
# Read-only inspection of this project:
dc ps --all
dc logs --no-color --tail 30 api
API_ID=$(dc ps --all --quiet api)
docker --context desktop-linux inspect "$API_ID" --format '{{.Id}} {{.State.Status}} {{json .State.Health}} {{.RestartCount}} {{json .Mounts}} {{json .HostConfig.PortBindings}}'
dc exec -T api python -c 'import http.client; c=http.client.HTTPConnection("api",8000,timeout=3); c.request("GET","/counter"); r=c.getresponse(); print(r.status,r.read().decode()); c.close()'
dc exec -T api python -c 'import os; print("uid/gid:",os.getuid(),os.getgid()); print("data owner/mode:",os.stat("/data").st_uid,oct(os.stat("/data").st_mode & 0o777))'
```

Record the initial counter, then deliberately change only this lab's state:

```bash
dc exec -T api python -c 'import http.client; c=http.client.HTTPConnection("api",8000,timeout=3); c.request("POST","/increment"); r=c.getresponse(); print(r.status,r.read().decode()); c.close()'
# After recording the increment, recreate only this service, retaining its volume:
dc up -d --no-build --pull never --force-recreate --wait --wait-timeout 60 api
```

Repeat GET `/counter`: it should retain the increment while the container ID
changes. Confirm the same named volume is attached before and after recreation.

### Controlled nonzero-exit experiment

Only after explicit failure-test approval: let the service run healthy for at
least 10 seconds, capture the exact container ID, project labels, RestartCount,
state, and counter. Docker documents a successful-start threshold for restart
policy monitoring; avoid testing during early startup. The completed test used SIGINT after verifying `/proc/1/cmdline` was
`python app.py` and `/proc/1/status` showed a caught SIGINT handler. Python's
default handler raised unhandled `KeyboardInterrupt`, producing main-process
exit 130. Unlike SIGTERM's explicit exit-0 handler, this exercises nonzero-exit
recovery. It is not SIGKILL or a power-loss durability test. Before repeating,
verify the exact current container ID, project labels, PID namespace and handler;
stop if they differ. Signal **only this service's main process** using its own
non-root Python runtime:

```bash
# Destructive to this project's process only; approval required before use.
dc exec -T api python -c 'import os, signal; os.kill(1, signal.SIGINT)'
```

The exec command may exit 0 or fail as the container restarts; record its CLI
exit separately from main-process exit evidence. In the completed run the sender
exited 0, while the API die event recorded exit 130. Poll the recorded
container ID and health for at most 60 seconds. Expected: same container ID,
increased RestartCount, healthy HTTP response, unchanged persisted counter.
Capture a bounded event observer before triggering failure if exact die/exit-code
evidence is needed; inspection after restart may no longer retain it. Do not use
`docker stop`/`docker kill` as substitutes, add a failure endpoint, or change the
policy to make a failing experiment pass. Stop and report if recovery fails.

## Cleanup and limitations

After collecting evidence and approval, `dc down --timeout 10` removes project
containers/default network but **retains the named volume and images**. Check
project ownership first. Do not use `--remove-orphans`, image-removal flags, prune,
or broad cleanup. Inspect the retained volume and compare unrelated inventories.
A later approved `up` should recover the same state after `down`; that specific
post-down startup remains untested (recreation and automatic restart passed).

`docker compose down --volumes` additionally removes project-declared named
volumes and attached anonymous volumes. In this lab it would delete the counter
state. It is **not part of ordinary cleanup** and needs separate explicit
approval acknowledging data loss. Do not run it during the planned experiment.

This is a single-process, single-writer learning service: no concurrent writers,
replicas, file locking, database transactions, authentication, TLS, backup,
request-size hardening, or production HTTP server. Health/counter requests, runtime ownership, recreation persistence, SIGINT
nonzero-exit recovery, graceful exit and scoped cleanup passed in this environment.
The old container's exit during recreation was not independently captured. SIGKILL,
power-loss durability, disk-full/corruption handling, restart-budget exhaustion,
and post-down startup persistence remain untested. Version-specific base
`python:3.12.16-slim-bookworm` is still a mutable tag, not a digest-pinned or
security-scanned reproducible build. No claim of production readiness.

- [Docker restart policies](https://docs.docker.com/engine/containers/start-containers-automatically/)
- [Docker volumes](https://docs.docker.com/engine/storage/volumes/)
- [Compose down](https://docs.docker.com/reference/cli/docker/compose/down/)
