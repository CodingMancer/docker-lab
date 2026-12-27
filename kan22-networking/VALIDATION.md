# KAN-22 — Phase 1 and Phase 2 validation

This record consolidates observed Phase 1 CLI output and Docker Desktop logs,
and Phase 2 container communication test results. Documentation edits did not
rerun Docker commands. Timestamps are UTC on **December 27, 2026** unless stated
otherwise. In America/New_York, Phase 1 occurred on December 26 evening;
Phase 2 occurred on December 27 morning.
Local usernames, socket/home paths, automatically allocated private subnet and
gateway values, and the unrelated workload's network name are omitted or redacted.
IDs are Docker object identifiers, not addresses or credentials.

## Git preparation

Observed: KAN-21 PR #3 was merged into `main` at `2026-12-27T01:56:00Z`,
merge commit `c9bf7857ab0a3d32188b2452b024f659f4fed949`.
Local `main` fast-forwarded, then `feature/KAN-22-docker-networking` was created.
The only pre-existing untracked file was `.DS_Store`; it was left untouched.

## Initial network inventory

Commands executed during Phase 1:

```bash
docker context show
docker --context desktop-linux network ls
docker --context desktop-linux network inspect bridge --format '{{json .}}'
```

Context output: `desktop-linux`. Sanitized initial inventory:

```text
NETWORK ID     NAME                         DRIVER    SCOPE
97d73dda599b   bridge                       bridge    local
2b4ab593b97d   <unrelated-workload-network> bridge    local
8dce42be0232   host                         host      local
0bdd0ea49480   none                         null      local
```

The unrelated network was inventoried, not changed. Initial bridge inspection
reported creation at `2026-12-26T14:26:14.076260708Z`, local scope, bridge driver,
IPv4 enabled, IPv6 disabled, and `Containers={}`. No active endpoints were listed;
this does not mean no stopped containers reference the network.

The sandbox initially denied Docker socket access. The same authorized
inspection succeeded with the required local access; no socket configuration was
changed.

## Network creation and inspection

The inventory showed no `kan22-bridge`, so the following was executed once:

```bash
docker --context desktop-linux network create --driver bridge --label lab=KAN-22 kan22-bridge
```

Observed output:

```text
c9784dc5a34e66870dc7527ef7e31e16310cd73d02a56fafc50d599f2c803f62
```

Follow-up commands:

```bash
docker --context desktop-linux network inspect kan22-bridge --format '{{json .}}'
docker --context desktop-linux network ls
```

Selected inspection fields, preserving observed values with addressing redacted:

```json
{
  "Name": "kan22-bridge",
  "Id": "c9784dc5a34e66870dc7527ef7e31e16310cd73d02a56fafc50d599f2c803f62",
  "Created": "2026-12-27T02:09:48.018011083Z",
  "Scope": "local",
  "Driver": "bridge",
  "EnableIPv4": true,
  "EnableIPv6": false,
  "IPAM": {
    "Driver": "default",
    "Options": {},
    "Config": [{"Subnet": "<redacted>", "Gateway": "<redacted>"}]
  },
  "Internal": false,
  "Attachable": false,
  "Ingress": false,
  "Options": {
    "com.docker.network.enable_ipv4": "true",
    "com.docker.network.enable_ipv6": "false"
  },
  "Labels": {"lab": "KAN-22"},
  "Containers": {}
}
```

Docker assigned a different subnet from the default bridge. No custom subnet,
host-port mapping, or container attachment was requested. `Internal=false` means
external connectivity is not disabled by the network's internal flag. Separate
bridge membership provides default separation, not proven application isolation.
`Attachable=false` does not prohibit ordinary standalone containers from using
this local bridge with `--network`.

The final inventory contained the same named networks plus `kan22-bridge`.
The unrelated, `host`, and `none` network IDs were unchanged; the default bridge
ID changed as described below.

## Default-bridge identity investigation

Phase 1 stopped after observing this difference, then an explicitly authorized
read-only investigation inspected current network state and available logs.

| Observation | Value |
| --- | --- |
| Initial default bridge ID | `97d73dda599b` |
| Subsequent/current default bridge ID | `22ff53ecd7022959b1220c25fd924f819b107b88c16a5fdb7f8fedde5ad163be` |
| Current bridge creation | `2026-12-27T02:09:47.76692175Z` |
| Current bridge driver / scope | `bridge` / `local` |
| Current bridge connected containers | `{}` |
| Current bridge IP configuration | IPv4 enabled, IPv6 disabled; same reported subnet/gateway as initial inspection |

Read-only investigation commands included:

```bash
docker context show
docker context inspect desktop-linux --format '{{json .Endpoints.docker}}'
docker --context desktop-linux info --format 'ID={{.ID}} Name={{.Name}} ServerVersion={{.ServerVersion}} OS={{.OperatingSystem}} OSType={{.OSType}} Architecture={{.Architecture}} SystemTime={{.SystemTime}} LiveRestore={{.LiveRestoreEnabled}}'
docker --context desktop-linux network inspect bridge kan22-bridge --format '{{json .}}'
docker --context desktop-linux ps -a --format '{{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Networks}}'
```

Observed daemon: `docker-desktop`, Engine `29.10.2`, OS `Docker Desktop`, Linux
`aarch64`, `LiveRestore=false`. The context used the existing local Unix socket.
The daemon ID was recorded during investigation, but no pre-transition daemon ID
was captured, so an identity comparison across startup is unavailable.

### Startup and cache evidence

Read-only review of Docker Desktop's `com.docker.backend.log` and VM `init.log`
found the following. Messages below are selected excerpts, not complete logs.

| Timestamp (UTC) | Observed log evidence |
| --- | --- |
| `02:09:38.843513000` | Backend: `cache << GET /v1.57/networks` |
| `02:09:38.895887000` | Backend: `cache << GET /v1.57/networks/bridge` |
| `02:09:46.201815000` | Backend idle component: `starting VM` |
| `02:09:46.203088000` | `idle -> busy`; idle duration `8h57m3.710736667s`; reason identified one Docker CLI call to `/v1.57/networks/create` |
| `02:09:46.207380000` | Engine state `stopped -> starting` |
| `02:09:47.555074333` | Daemon: `Starting up` |
| `02:09:47.766921750` | Current default bridge creation timestamp from inspection |
| `02:09:47.920349792` | Daemon: `Daemon has completed initialization` |
| `02:09:47.924709000` | Engine state `starting -> running` |
| `02:09:48.018011083` | `kan22-bridge` creation timestamp from inspection |
| `02:09:48.043361000` | Backend: `busy -> idle` |

**Supported interpretation:** the initial inspection returned cached pre-startup
network metadata. The approved network-create request woke Docker Desktop's
Linux VM, and startup recreated the default bridge before creating the lab
network. Timing and cache/startup messages strongly support this explanation.
There was no captured explicit default-bridge recreation event, so that specific
causal step is inferred. No command was issued to replace the default bridge,
restart Docker, or change Desktop settings.

### Workload observations and investigation limits

- High-level inventory showed all existing containers stopped, including unrelated
  workloads with completion times months before this investigation.
- Read-only state inspection of retained KAN-19 containers and `kan21-test` showed
  historical start/finish timestamps, expected exit codes (`0`, with the
  intentional failure remaining `7`), and empty stored errors.
- No new disruption was evident from those observations. This does **not** prove
  application health, historical network availability, or absence of every effect.
  No application requests, container starts, or workload-content inspection were
  performed. Protected workloads received only high-level inventory checks.
- Two historical network-event queries returned no output before being
  interrupted. Even the query with an elapsed end time did not complete promptly;
  no complete event history was obtained. Absence of output is not evidence that
  no events occurred.
- Repeated daemon info returned the same `SystemTime`,
  `2026-12-27T02:14:48.064823958Z`. Cached Desktop responses while idle limit its
  usefulness as a live clock. Startup time is supported by logs; current daemon
  uptime was not reliably established.
- No Phase 2 DNS, HTTP, cross-network, or published-port tests were run.

## Phase 1 disposition

The evidence supports continuing documentation without repairs. `kan22-bridge`
remains available and empty for an approved Phase 2 session. No unrelated Docker
resources or UTM services were changed. There was no cleanup, staging, commit,
push, or PR creation. See the [learning guide](README.md) for the conceptual
comparison and planned communication tests.

## Phase 2 — Container communication tests

Executed on **December 27, 2026**, with the test script recording
`2026-12-27T09:49:27.904031+00:00`. These are directly observed command results,
not operator-reported tests. Prior Phase 1 limitations above remain historical.
No unrelated application-health checks were added.

### Preparation

`git status --short --branch` confirmed `feature/KAN-22-docker-networking`, with
only `.DS_Store` and the new documentation directory untracked. Read-only
inspection confirmed context `desktop-linux`, an empty `kan22-bridge` with label
`lab=KAN-22`, and no existing `kan22-health-api` or `kan22-client` names.

```bash
docker context show
docker --context desktop-linux network inspect kan22-bridge --format 'Name={{.Name}} ID={{.Id}} Driver={{.Driver}} Scope={{.Scope}} Labels={{json .Labels}} Containers={{json .Containers}}'
docker --context desktop-linux image ls --format '{{.Repository}}:{{.Tag}} {{.ID}}'
docker --context desktop-linux ps -a --format '{{.Names}}'
docker --context desktop-linux image inspect kan20-health:v1 --format 'ID={{.Id}} OS={{.Os}} Architecture={{.Architecture}} User={{.Config.User}} Cmd={{json .Config.Cmd}}'
```

Selected output:

```text
Name=kan22-bridge ID=c9784dc5a34e66870dc7527ef7e31e16310cd73d02a56fafc50d599f2c803f62 Driver=bridge Scope=local Labels={"lab":"KAN-22"} Containers={}
ID=sha256:6bb86447ce321c8a31445c68870d8bf8873c5da40a18296a343cccb3b49177d9 OS=linux Architecture=arm64 User=10001:10001 Cmd=["python","-u","app.py"]
```

The existing KAN-20 image was reused unchanged for both containers. Its Python
standard library supplied the client tools, avoiding downloads or installations.

### Start only lab-specific containers

```bash
docker --context desktop-linux run --pull=never -d --name kan22-health-api --label lab=KAN-22 --network kan22-bridge --cap-drop ALL --security-opt no-new-privileges=true kan20-health:v1
docker --context desktop-linux run --pull=never -d --name kan22-client --label lab=KAN-22 --network kan22-bridge --cap-drop ALL --security-opt no-new-privileges=true kan20-health:v1 python -u -c 'import time; print("KAN-22 client ready", flush=True); time.sleep(300)'
```

Output, respectively (both CLI exit statuses 0):

```text
27c47dbc21ea9e6e4cf0e85ec4f0aa58972c0bc8248664a2270f3d22f3ca9a20
3af58a1fc287706644f2f2d7a19b471cfc67d30ca677dc75dd86292f920660a9
```

No ports, mounts, privileged mode, restart policies, or additional networks were
requested. The client process was bounded to 300 seconds.

### DNS, HTTP, and negative localhost check

Actual test command (no external packages or proxies used):

```bash
docker --context desktop-linux exec -i kan22-client python - <<'PYTEST'
import datetime, http.client, json, socket
print('UTC=' + datetime.datetime.now(datetime.timezone.utc).isoformat())
addresses=sorted({row[4][0] for row in socket.getaddrinfo('kan22-health-api',8000,type=socket.SOCK_STREAM)})
assert addresses
print('DNS name=kan22-health-api resolved_count=' + str(len(addresses)))
c=http.client.HTTPConnection('kan22-health-api',8000,timeout=5)
c.request('GET','/health')
r=c.getresponse(); body=r.read().decode()
print('HTTP status=' + str(r.status)); print('Content-Type=' + str(r.getheader('Content-Type'))); print('Body=' + body)
assert r.status==200 and json.loads(body)=={'status':'healthy'}
c.close()
loopbacks={row[4][0] for row in socket.getaddrinfo('localhost',8000,type=socket.SOCK_STREAM)}
import ipaddress
assert all(ipaddress.ip_address(a).is_loopback for a in loopbacks)
print('localhost resolves only to loopback')
try:
    with socket.create_connection(('localhost',8000),timeout=3):
        raise AssertionError('Unexpected listener on client localhost:8000')
except ConnectionRefusedError:
    print('localhost:8000 connection refused (expected; API is a different container)')
print('PASS: DNS, HTTP, and client-localhost checks')
PYTEST
```

Output (CLI exit status 0):

```text
UTC=2026-12-27T09:49:27.904031+00:00
DNS name=kan22-health-api resolved_count=1
HTTP status=200
Content-Type=application/json
Body={"status": "healthy"}
localhost resolves only to loopback
localhost:8000 connection refused (expected; API is a different container)
PASS: DNS, HTTP, and client-localhost checks
```

The resolved address was deliberately not printed. The successful HTTP request
independently confirmed reachability through the container name. The localhost
negative test was a bounded TCP connection attempt, not an HTTP response test;
connection refusal confirmed no accepting listener there at that moment.

### Membership, configuration, and logs

```bash
docker --context desktop-linux network inspect kan22-bridge --format 'ID={{.Id}} Driver={{.Driver}} Scope={{.Scope}} Labels={{json .Labels}} {{range .Containers}}Member={{.Name}} {{end}}'
docker --context desktop-linux inspect kan22-health-api kan22-client --format 'Name={{.Name}} Status={{.State.Status}} Image={{.Image}} User={{.Config.User}} PortBindings={{json .HostConfig.PortBindings}} Mounts={{json .Mounts}} {{range $network, $config := .NetworkSettings.Networks}}Network={{$network}} {{end}}'
docker --context desktop-linux logs --tail 20 kan22-health-api
docker --context desktop-linux logs --tail 20 kan22-client
```

Inspection showed exactly `kan22-health-api` and `kan22-client` as members.
Both were running as `10001:10001`, used the inspected image ID, and reported
`PortBindings={}`, `Mounts=[]`, and only `Network=kan22-bridge`.
Selected logs (client address redacted; stdout/stderr ordering is not significant):

```text
<client-address> - - [27/Dec/2026 09:49:27] "GET /health HTTP/1.1" 200 -
KAN-20 health server listening on 0.0.0.0:8000
KAN-22 client ready
```

### Cleanup and shutdown warning

After successful communication tests, these commands were executed in sequence:

```bash
docker --context desktop-linux stop --timeout 10 kan22-health-api kan22-client
docker --context desktop-linux inspect kan22-health-api kan22-client --format 'Name={{.Name}} Status={{.State.Status}} ExitCode={{.State.ExitCode}} Error={{json .State.Error}}'
docker --context desktop-linux rm kan22-health-api kan22-client
docker --context desktop-linux network inspect kan22-bridge --format 'ID={{.Id}} Labels={{json .Labels}} Containers={{json .Containers}}'
docker --context desktop-linux ps -a --format '{{.Names}}'
```

Stop output named both containers. State inspection then reported:

```text
Name=/kan22-health-api Status=exited ExitCode=0 Error=""
Name=/kan22-client Status=exited ExitCode=137 Error=""
```

Removal output named only `kan22-health-api` and `kan22-client`. Network output:

```text
ID=c9784dc5a34e66870dc7527ef7e31e16310cd73d02a56fafc50d599f2c803f62 Labels={"lab":"KAN-22"} Containers={}
```

Final container-name inventory matched the pre-test inventory. The network remains
available. No existing KAN-19/20/21 or unrelated resources were removed or altered
by a requested command.

**Warning:** the API stopped cleanly, but the sleep client exited 137 after the
stop timeout. This is consistent with SIGKILL fallback for its PID-1 process,
which had no explicit SIGTERM handler. Exit code alone does not prove the signal
source; OOM state and daemon kill events were not collected before removal.
The sequential cleanup command had already removed both containers when this
warning was reviewed. No corrective resource changes were attempted. A future
exercise can explicitly handle SIGTERM or use an approved init process; this run
does not claim graceful client shutdown.

### Scope and limitations

DNS resolution, same-network health HTTP, and container-local loopback behavior
passed. No host ports were published; no Mac-side HTTP test was performed.
Cross-network isolation, default-bridge name lookup, internet access, TLS,
production readiness, and unrelated application health remain untested. The
network is still `Internal=false`; calling it isolated does not imply blocked
egress. No image build, pull, source modification, VM access, broad cleanup,
staging, commit, push, or PR creation occurred.
