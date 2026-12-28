# KAN-23 — Preparation and runtime validation

## Completed preparation evidence

These are observed read-only checks, not runtime acceptance:

- Branch: `feature/KAN-23-docker-compose`; initial Git status had only untracked
  `.DS_Store`, left untouched.
- Context: `desktop-linux`; `docker compose version`: `Docker Compose version v5.8.1`.
- First attempt could not reach the Docker socket. The operator subsequently
  opened Desktop and reported Engine availability; the resumed Compose project
  query succeeded. No settings or daemon lifecycle commands were issued.
- `docker --context desktop-linux compose ls --all --format json` showed one
  unrelated project with status `exited(2)` (name and local config path omitted).
  No `kan23-health-lab` project appeared.
- Container/network label queries for `com.docker.compose.project=kan23-health-lab`
  returned no entries. Network-name inventory had no `kan23-health-lab_default`;
  `docker image ls kan23-health-api` returned no entries. Unrelated resources
  were not inspected beyond inventory or modified.
- Reviewed KAN-20 source: Python standard-library HTTPServer, `0.0.0.0:8000`,
  `/health` HTTP 200 and healthy JSON, non-root user `10001:10001`. Its Dockerfile
  supplies Python 3.12, not a guaranteed curl/wget installation.
- `docker --context desktop-linux manifest inspect curlimages/curl:8.18.0`
  succeeded and included `linux/arm64/v8`. This fetched registry metadata only,
  not image layers. Client entrypoint behavior was untested at preparation; the runtime result below
  subsequently confirmed successful invocation.

## Configuration-only checks

Commands used from the repository root (no Engine resource creation):

```bash
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml config --quiet
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml config --services
```

Observed results: `config --quiet` exited 0 without output; `config --services`
exited 0 and printed `api` and `client`. A normalized JSON configuration review
confirmed project `kan23-health-lab`, its default network only, no published
ports or volumes, the expected build context, Python healthcheck, and
`service_healthy` dependency. Embedded Python syntax parsed successfully.
Markdown fences, local links, shell syntax, whitespace, and targeted privacy
checks passed. External documentation links and Markdown rendering were not
validated. Normalized configuration includes controller-local absolute build
paths, so its raw output is not copied into this document. Syntax/configuration success
cannot demonstrate a successful build, image entrypoint, readiness gate, DNS,
HTTP response, exit behavior, or cleanup.

## Runtime acceptance checklist — completed

The operator authorized the controlled session below. See the
[README](README.md) for repeat-session instructions requiring new approval.

- [x] Repeat context/project/network/image-tag collision checks and record a
  sanitized unrelated resource baseline. Stop on unexpected existing resources.
- [x] Approve the required build/pull and startup; record resolved image IDs and
  platform. No existing KAN-20 tag should be overwritten.
- [x] Confirm API running and healthy, including healthcheck result/exit code.
- [x] Confirm client starts after readiness and exits 0, with no stored error.
- [x] Capture client HTTP 200 headers and `{"status": "healthy"}` body; curl
  does not validate JSON itself, so inspect the response explicitly.
- [x] Confirm service-name resolution with the successful `http://api:8000/health`
  request and the supplementary Python DNS probe. Do not publish private IPs.
- [x] Inspect project network membership and confirm no published host ports,
  mounts, external networks, or unexpected project resources.
- [x] Record API and client logs, status, and exit codes before removal. An exited
  one-shot client is expected; nonzero is a failed acceptance result.
- [x] Approve project-scoped cleanup; inspect ownership, run only the documented
  `down`, and verify the project's containers/default network are gone.
- [x] Compare unrelated resource IDs/states against the baseline. Preserve images,
  KAN-22 network, prior lab data/resources, and UTM services.

## Remaining limitations

The controlled runtime tests below passed; they do not demonstrate all behavior. Cross-network isolation, host-port
access, recovery, resource consumption, security scanning, fresh-environment
reproduction, and production readiness are not demonstrated. Mutable base/client
tags limit build reproducibility. Both resolved images ran as Linux ARM64 in this session. Project-name availability
must be checked again before a repeat run. No containers, networks, volumes, or images were created,
changed, or removed during preparation; no staging, commit, push, or PR occurred.


## Controlled runtime session — December 27, 2026 (UTC)

These are directly observed Codex-executed results, not operator-reported checks.
Startup began at `2026-12-27T21:31:10.644021+00:00`.
No KAN-20 source or Dockerfile changes were made. Commands below were run from
the repository root; Python subprocess wrappers imposed the stated deadlines.

### Preflight and baseline

Branch was `feature/KAN-23-docker-compose`, with only `.DS_Store` and
`kan23-compose/` untracked. Engine connectivity succeeded: `docker-desktop`,
version `29.10.2`, Linux `aarch64`; Compose version remained `v5.8.1`.
Configuration-only validation again exited 0. Project inventory and label queries
showed no existing `kan23-health-lab` resources; the dedicated API image tag was
absent. The final Compose file was reviewed before startup.

Read-only preflight commands included:

```bash
docker --context desktop-linux info --format 'Name={{.Name}} Version={{.ServerVersion}} OS={{.OSType}} Arch={{.Architecture}}'
docker --context desktop-linux compose ls --all --format json
docker --context desktop-linux ps -a --format '{{.ID}} {{.Names}} {{.State}} {{.Networks}}'
docker --context desktop-linux network ls --format '{{.ID}} {{.Name}} {{.Driver}}'
docker --context desktop-linux volume ls --format '{{.Name}} {{.Driver}}'
docker --context desktop-linux image ls kan23-health-api --format '{{.Repository}}:{{.Tag}} {{.ID}}'
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml config --quiet
```

Baseline names, with unrelated workload identifiers redacted:

| Resource | Existing names / state |
| --- | --- |
| Containers (7) | `kan21-test`, `kan19-detached`, `kan19-exit-failure`, `kan19-exit-success`, `kan19-inspect`, two unrelated workload containers; all exited |
| Networks (5) | `bridge`, one unrelated workload network, `host`, `kan22-bridge`, `none` |
| Volumes (3) | `kan21-data`, `kan21-volumes-data`, one unrelated workload volume |

Exact baseline comparisons used container IDs/names/state/network names, network
IDs/names/drivers, and volume names/drivers. They did not read protected workload
contents, volume data, or application health. The default bridge ID at this
session's baseline differed from the historical Phase 1 ID; it stayed unchanged
through this session. Docker Desktop's earlier startup/cache investigation is
recorded in KAN-22, not independently repeated here.

### Build, pull, and bounded startup

```bash
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml build api
docker --context desktop-linux image ls --quiet curlimages/curl:8.18.0
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml pull client
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml up -d --no-build --pull never
```

Build exited 0 within a 600-second wrapper deadline; WORKDIR and COPY layers were
cached. Base resolved to
`python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`.
The client image was absent, so only its configured image was pulled, exiting 0
within a 300-second deadline. No client build or other service pull was requested.
Startup used a 90-second deadline, followed by at most 60 seconds of one-second
polling for healthy API and exited-zero client. All completed without timeout.

Resolved image IDs (both `linux/arm64`, retained after cleanup):

```text
kan23-health-api:local
sha256:95936393ad9303353e2088df47da8143fecb8707534b45629d0bec3cff0e990f
curlimages/curl:8.18.0
sha256:d94d07ba9e7d6de898b6d96c1a072f6f8266c687af78a74f380087a0addf5d17
```

Selected startup output:

```text
Network kan23-health-lab_default Created
Container kan23-health-lab-api-1 Started
Container kan23-health-lab-api-1 Waiting
Container kan23-health-lab-api-1 Healthy
Container kan23-health-lab-client-1 Starting
Container kan23-health-lab-client-1 Started
api health=healthy client exit=0
```

### Readiness, HTTP, DNS, and configuration evidence

```bash
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml ps --all
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml logs --no-color --tail 20 api client
docker --context desktop-linux inspect kan23-health-lab-api-1 kan23-health-lab-client-1
docker --context desktop-linux logs kan23-health-lab-client-1
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml exec -T api python -c 'import socket; print("api resolves:", bool(socket.getaddrinfo("api", 8000)))'
docker --context desktop-linux network inspect kan23-health-lab_default --format 'ID={{.Id}} Driver={{.Driver}} Scope={{.Scope}} Labels={{json .Labels}} {{range .Containers}}Member={{.Name}} {{end}}'
docker --context desktop-linux image inspect kan23-health-api:local curlimages/curl:8.18.0 --format 'Tags={{json .RepoTags}} ID={{.Id}} Digests={{json .RepoDigests}} Platform={{.Os}}/{{.Architecture}}'
```

Inspection JSON was parsed to check health/timing and absence of mounts, published
ports, and additional networks. Selected observations:

| Observation | Result |
| --- | --- |
| API start | `2026-12-27T21:31:10.89445376Z` |
| First successful healthcheck end | `2026-12-27T21:31:16.059207971Z`; exit 0, empty output |
| Client start | `2026-12-27T21:31:16.494324429Z` |
| Client finish | `2026-12-27T21:31:16.555201596Z`; exited 0, empty stored error |
| API during inspection | running, healthy, failing streak 0; four retained healthcheck entries all exit 0 |
| Supplementary DNS probe | `api resolves: True` |
| Both service configurations | `Mounts=[]`, `PortBindings={}`, only `kan23-health-lab_default` |
| Default network | driver `bridge`, scope `local`, project label `kan23-health-lab` |
| Active network endpoint at inspection | API only; client had already exited |

A Python comparison confirmed successful healthcheck completion preceded client
process startup. This plus Compose's Waiting/Healthy/Starting output supports the
readiness gate on this run. No deliberately unhealthy-start scenario was tested.
A running API's inspection ExitCode field is not a completed-process result;
its actual stop exit code was collected during cleanup below.

Direct stored client log, with CLI exit 0 and empty stderr:

```text
HTTP/1.0 200 OK
Server: BaseHTTP/0.6 Python/3.12.16
Date: Sun, 27 Dec 2026 21:31:16 GMT
Content-Type: application/json
Content-Length: 21

{"status": "healthy"}
```

The response body was independently parsed with `json.loads` and compared with
`{"status": "healthy"}`. The configured URL used `api`, without a fixed address,
and succeeded with proxy bypass. Together with the DNS probe, this supports
service-name resolution. No packet capture or separate client DNS-query trace
was collected. API logs showed healthcheck and client requests returning 200;
private client addresses are omitted here.

**Logging observation:** the combined Compose log output showed headers but
omitted the client's JSON line without a trailing newline. Direct container logs
contained the complete body; this was used for acceptance rather than treating
the combined display as proof of a missing response. No configuration change
was required.

### Scoped cleanup and preservation

Before cleanup, project labels and the exact two-service membership were checked.
The API was first stopped to collect its completed exit status. Commands were
wrapped with deadlines of 30 seconds for stop and 45 seconds for down:

```bash
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml stop --timeout 10 api
docker --context desktop-linux inspect kan23-health-lab-api-1 kan23-health-lab-client-1 --format 'Name={{.Name}} Status={{.State.Status}} ExitCode={{.State.ExitCode}} Error={{json .State.Error}}'
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml down --timeout 10
```

```text
Name=/kan23-health-lab-api-1 Status=exited ExitCode=0 Error=""
Name=/kan23-health-lab-client-1 Status=exited ExitCode=0 Error=""
Container kan23-health-lab-client-1 Removed
Container kan23-health-lab-api-1 Removed
Network kan23-health-lab_default Removed
```

All commands exited 0. No volume/image-removal flags or broad cleanup were used.
Post-cleanup label queries for project containers, networks, and volumes returned
no entries. Comparison with the captured baseline reported:

```text
containers: baseline matches exactly (7)
networks: baseline matches exactly (5)
volumes: baseline matches exactly (3)
PASS no project-labeled containers/networks/volumes remain
```

Both recorded image IDs were still locally inspectable. Inventory comparisons
confirm retained resources at the measured metadata level; they do not prove
unchanged volume contents or application-level health. No UTM access or unrelated
resource mutation commands were issued. `.DS_Store` remained untouched. No
staging, commit, push, or PR operation occurred.


## Authorized repeat validation — December 27, 2026 (UTC)

This is an additional directly observed run after commit
`bd9752099d4bedba1ee2b9de999cd3c818439e1d`; the preceding session remains
historical evidence. The same committed Compose configuration and unchanged
KAN-20 source were used. Git preflight showed the expected feature branch,
no tracked edits, and only untracked `.DS_Store`.

### Preflight and execution

Engine connectivity succeeded on `desktop-linux` (Engine `29.10.2`, Linux
`aarch64`). Compose configuration validation passed. Existing Compose inventory
showed only the unrelated exited project; KAN-23 project-label queries and
container/network/volume-name checks found no collision. The retained API image
matched the preceding session's recorded ID before rebuilding:
`sha256:95936393ad9303353e2088df47da8143fecb8707534b45629d0bec3cff0e990f`.
This was an expected retained image, not an unexplained tag conflict.

Read-only inventory used the same baseline commands documented above. The
baseline contained seven exited containers (the five retained KAN-19/21 lab
containers and two unrelated containers), five networks (`bridge`, `host`,
`none`, `kan22-bridge`, and the unrelated project network), and three volumes
(`kan21-data`, `kan21-volumes-data`, and an unrelated volume). Private paths and
unrelated workload identifiers are omitted.

Commands executed, with the same explicit project/configuration throughout:

```bash
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml config --quiet
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml build api
docker --context desktop-linux image ls --quiet curlimages/curl:8.18.0
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml up -d --no-build --pull never
```

Build and startup exited 0. The client image was already present; **no pull was
performed**. Build, startup, and completion checks had respective deadlines of
600 seconds, 90 seconds, and 60 seconds after startup (one-second polling).
All completed within their bounds. The build reused cached WORKDIR/COPY layers
and the same resolved Python base digest as the preceding run.

The rebuilt API received a new image index ID:
`sha256:216572e284445358987f261580b15c84ec2c29df4e39bb079c618d9c04e7d559`.
Build output showed the same application image manifest/config digests but a
new provenance attestation and index. An unchanged source/cache hit therefore
is not a claim of identical full image-index bytes. The curl image ID remained
`sha256:d94d07ba9e7d6de898b6d96c1a072f6f8266c687af78a74f380087a0addf5d17`.
Both inspected images report `linux/arm64`.

### Observed results

| Check | Observed evidence |
| --- | --- |
| Startup invocation time | `2026-12-27T22:51:48.971396+00:00` |
| API process start | `2026-12-27T22:51:49.142776292Z` |
| First retained successful healthcheck end | `2026-12-27T22:51:54.306896627Z`; exit 0 |
| Client process start | `2026-12-27T22:51:54.742467794Z` |
| Client finish | `2026-12-27T22:51:54.827826919Z`; exit 0, empty stored error |
| API during inspection | healthy, failing streak 0; five retained successful healthcheck entries |
| DNS probe | `api resolves: True` |
| Both services | no mounts, no published ports; only `kan23-health-lab_default` |
| Active network member at inspection | API only, since the one-shot client had exited |

The startup output again reported API Waiting, then Healthy, then client
Starting/Started. Python inspection checks confirmed a successful healthcheck
completed before client process startup. The direct client log was parsed to
require HTTP 200 and the exact expected JSON object:

```text
HTTP/1.0 200 OK
Server: BaseHTTP/0.6 Python/3.12.16
Date: Sun, 27 Dec 2026 22:51:54 GMT
Content-Type: application/json
Content-Length: 21

{"status": "healthy"}
```

Evidence was collected with `docker inspect` on the two project containers,
`docker logs` on the client, the same API Python DNS probe and formatted network
inspection documented in the first session, and project-scoped Compose logs.
The client request used the configured `http://api:8000/health` URL with proxy
bypass; no fixed address or host port was used. The combined Compose log view
again omitted the body without a trailing newline; direct logs contained it.
This was a display limitation, not a failed HTTP response. The separate DNS probe
ran inside the API; no client-side DNS packet trace was captured.

### Cleanup and preservation

After checking project ownership and exactly two expected services:

```bash
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml stop --timeout 10 api
docker --context desktop-linux inspect kan23-health-lab-api-1 kan23-health-lab-client-1
docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml down --timeout 10
```

Stop/down used outer deadlines of 30/45 seconds and exited 0. Inspection before
removal showed **API exited 0 after controlled stop**, and **client exited 0 after
its one-shot request**, with empty stored errors. Both containers and only the
project default network were removed. No volume/image-removal flags were used.

Post-cleanup comparison matched every captured baseline entry: seven container
IDs/names/states/network names, five network IDs/names/drivers, and three volume
names/drivers. No project-labeled containers, networks, or volumes remained.
The rebuilt API and existing curl image were retained and inspected successfully.
KAN-21 volumes and KAN-22 network were neither attached nor mutated by commands.

Cleanup verification completed at `2026-12-27T22:52:36.794650+00:00`.

This repeat strengthens evidence for this existing environment; it does not
establish fresh-environment reproducibility, recovery, deliberately unhealthy
startup handling, cross-network isolation, host-port access, vulnerability
status, or production readiness. Preservation checks cover inventory metadata,
not volume contents or unrelated application health. No UTM access, unrelated
resource mutation, staging, commit, push, or PR action occurred during this run.
Only this validation record was updated; README instructions remain applicable.
