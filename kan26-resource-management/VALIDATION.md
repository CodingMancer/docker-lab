# KAN-26 — Preparation and controlled runtime validation

## Historical Git preparation and static implementation

- Verified repository `CodingMancer/docker-lab`, branch
  `feature/KAN-26-resource-management`, HEAD
  `69902676680b7c52d57cccd2cb5fe8a0b5e8f14b`.
- Before implementation, only untracked root `.DS_Store` existed; no tracked or
  staged changes and no KAN-26 directory. Prior labs were not modified.
- Earlier read-only environment preflight reported 11 Engine-visible CPUs,
  8,319,303,680 bytes VM memory, cgroup v2, and CPU-quota/memory-limit support.
  Seven containers were stopped. Live stats and container cgroup counter access
  were not demonstrated; these historical observations are not new measurements.
- Implemented only five requested files with standard-library-only workloads,
  a non-root Dockerfile and restricted build context. No Docker commands or
  workloads were executed during this implementation phase.

## Historical static checks

Completed: Python AST/in-memory compilation passed with no bytecode artifacts.
Isolated argument-validator checks passed for five valid/default cases and fourteen
invalid cases (including missing memory ceiling, caps, NaN/infinity, invalid
numbers and incompatible step/ceiling). Only validator definitions were executed;
no workload, main function or signal handler was invoked. Static logic review
confirmed monotonic deadlines, bounded CPU batches, capped incremental allocation,
retained chunks, no catch-up bursts, and flag-based signal exits. Dockerfile
ENTRYPOINT/CMD JSON, version/non-root settings and dockerignore allowlist passed
static consistency review. Markdown fences/local links, shell syntax, whitespace,
file modes and targeted privacy checks passed. Hadolint was not available;
Dockerfile build/frontend validation, external-link availability and Markdown
rendering were not performed. No workload execution, dependency
installation, image build, CPU/memory experiment, or intentional OOM is part of
static validation. Source review can establish intended bounds, not actual kernel
limit enforcement or observed resource consumption.

## Runtime plan and completed status

The operator approved the controlled session below. Repeat use of the
[README](README.md) requires approval. Run one bounded
experiment at a time; preserve previous labs and data. Sanitize addresses, local
paths and unrelated workload names when recording results.

| Stage | Planned check / evidence | Status |
| --- | --- | --- |
| Baseline | Context/Engine/platform/allocation; current workload pressure; container IDs/states, image tag/IDs, network IDs, volume metadata; no KAN-26 collisions; preserve KAN-21/22 and retained prior lab images/data | Passed within recorded scope |
| Build/inspect | Build only kan26-workload:v1 with bounded deadline; record base/image digest/platform, non-root UID, ENTRYPOINT/CMD, no dependency installs; confirm canonical source unchanged | Passed within recorded scope |
| Idle | 20 seconds, 0.5 CPU, 128 MiB memory with same memory+swap total; no network/ports/mounts/privileges/restart policy; start/finish logs, stats baseline, natural exit 0, OOMKilled=false | Passed within recorded scope |
| CPU quota | 20 seconds at 0.5 CPU and 128 MiB; inspect actual limits, sparse timestamped stats, work batches/checksum logs, same isolation flags, exit/OOM fields | Passed within recorded scope |
| Throttling | Confirm cgroup v2 location belongs to owned container; capture cpu.max plus two cpu.stat samples; positive throttling deltas are evidence, configured quota or stats percentage alone is not | Passed within recorded scope |
| CPU no-quota control | Separate approval, fresh name, same one-stream 20-second workload and 128 MiB cap, omit only quota; compare repeated observations and counters; no all-core load | Passed within recorded scope |
| Memory | 20 seconds, explicit 16 MiB ceiling, 1 MiB steps each second; 0.5 CPU/128 MiB total memory+swap cap; observe bounded growth and retained payload, Python overhead, stats, no expected OOM | Passed within recorded scope |
| Signals | Separate approved idle SIGTERM test; capture reason=signal and exit 0; if forced kill occurs, record it rather than call shutdown graceful | Passed within recorded scope |
| Diagnostics | Inspect stopped state, exit/error/OOM fields; compare logs and bounded events as needed; record missing telemetry and probe overhead without escalating permissions | Passed within recorded scope |
| Cleanup/preservation | Inspect before exact-container removal; no broad cleanup; retain image; compare prior container/network/volume/image identities; .DS_Store untouched | Passed within recorded scope |

Use an outer runtime/observer deadline of 45 seconds and no more than 30 seconds
of requested workload time. A timeout or unexpected nonzero/OOM outcome requires
stopping and reporting before scope changes, retries or additional cleanup.
Build deadlines are separate from workload duration. Do not use privileged access,
host mounts, or cgroup permission changes if telemetry is unavailable.

## Intentional OOM and other untested scenarios

Intentional OOM requires **separate explicit approval**, a revised scoped plan,
and acceptance of expected process termination; it is not authorized by the
initial memory experiment. Do not disable the OOM killer, silently increase
limits, exceed the workload's hard caps, or stress the host to manufacture evidence.

The session below verified builds, duration completion, idle SIGTERM,
bounded payload growth, Docker stats, configured limits, readable cgroup paths,
CPU throttling counters and cleanup. It did not test intentional memory-limit
exhaustion/OOM, argument-error exits inside containers, CPU/memory-mode signal
interruption, portability or host-pressure behavior. No production-capacity,
benchmark, security-scan or full reproducibility claim is made. Single timing/stats
samples would remain limited evidence even after a successful session.

The static implementation phase did not change Docker resources. The later
authorized session below created only scoped KAN-26 resources. No UTM settings,
previous labs, Git configuration, staging, commits, pushes, PRs, prior branches,
stashes, or backups were changed.


## Controlled runtime session — directly observed evidence

No measurements in this section are inferred from configured flags alone.
Local usernames, home/temp paths and unrelated workload names are omitted.
Only README.md and VALIDATION.md were edited; implementation/build inputs were
checksum-verified unchanged afterward.

Preflight UTC: `2026-12-28T13:17:23.605067+00:00`. Cleanup UTC:
`2026-12-28T13:20:55.255404+00:00`.

### Preflight, baseline, and build

Verified branch `feature/KAN-26-resource-management`, HEAD
`69902676680b7c52d57cccd2cb5fe8a0b5e8f14b`, exactly five intended lab files,
no tracked/staged edits, and untouched root `.DS_Store`. Engine `29.10.2`, Linux
ARM64, 11 visible CPUs, 8,319,303,680 bytes memory, cgroup v2/cgroupfs. No resource
allocation/settings changes were made. All seven pre-existing containers were
stopped; this is not a measurement of free host capacity.

Read-only baseline used formatted `docker ps -a`, `docker image ls --no-trunc`,
`docker network ls`, and `docker volume ls`. A filtered KAN-26 label lookup and
name/tag checks found no collision, followed by stable repeated network listings.
Baseline counts: seven containers, fifteen tagged-image entries, five networks,
four volumes. Saved prior-lab identities were compared; KAN-21 named volumes,
KAN-22 bridge, KAN-23/24 images and retained KAN-24 data, and all four KAN-25 tags
were present. Protected workload contents were not accessed.

```bash
docker --context desktop-linux build --progress=plain -t kan26-workload:v1 kan26-resource-management
docker --context desktop-linux image inspect kan26-workload:v1
```

Build exited 0 within a 600-second outer deadline. Resolved base:
`python:3.12.16-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`.
Image ID: `sha256:9d03d0aa5d3f52e0d4b753ce9a088d9ed842697c0982a65da33aad84d33afe33`; logical Size
`210880276` bytes; platform `linux/arm64`.

Inspection confirmed Config.User `10001:10001`, ENTRYPOINT
`["python","workload.py"]`, CMD `["idle","--duration","20"]`, and no exposed ports.
The build added only the application and runtime account, with no pip/apt package
installation. This is not an exhaustive inherited-package audit or security scan.

### Actual runs and safety settings

All experiments ran sequentially with the same 20-second requested duration and
45-second outer observation deadline. No intentional OOM, retries, restart policy,
network access, ports, mounts or privileges were used. Commands executed:

```bash
docker --context desktop-linux run --pull=never -d --name kan26-idle --label lab=KAN-26 --network none --cpus=0.5 --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 idle --duration 20
docker --context desktop-linux run --pull=never -d --name kan26-cpu-noquota --label lab=KAN-26 --network none --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 cpu --duration 20
docker --context desktop-linux run --pull=never -d --name kan26-cpu-half --label lab=KAN-26 --network none --cpus=0.5 --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 cpu --duration 20
docker --context desktop-linux run --pull=never -d --name kan26-memory --label lab=KAN-26 --network none --cpus=0.5 --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 memory --duration 20 --max-mib 16 --step-mib 1 --interval 1
docker --context desktop-linux run --pull=never -d --name kan26-signal --label lab=KAN-26 --network none --cpus=0.5 --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 idle --duration 20
```

The fifth idle run was stopped early only for the approved SIGTERM experiment.
Image/config checks on every container confirmed non-root user, network `none`,
no mounts or port bindings, no privileged flag, memory and total memory+swap
both `134217728` bytes, PIDs limit 32, capability drop ALL, and
no-new-privileges. NanoCPUs was `500000000` except no-quota control (`0`).
These inspect fields establish configuration; observations below establish the
measured subset of effects. None of the runs exhausted its memory limit.

### Docker stats samples

Four `docker stats --no-stream --format '{{json .}}'` observations were taken
per natural-completion run, targeting elapsed times near 1, 6, 11, and 16 seconds.
The signal test had one sample. The command's sampling delay means actual sample
completion times differ from targets. All displayed memory limits were 128 MiB.

| Run | Sample completion UTC | CPU | Memory used / limit |
| --- | --- | --- | --- |
| idle | `2026-12-28T13:18:35.890354+00:00` | 0.07% | 19.35MiB / 128MiB |
| idle | `2026-12-28T13:18:40.888290+00:00` | 0.04% | 19.95MiB / 128MiB |
| idle | `2026-12-28T13:18:45.982893+00:00` | 0.03% | 19.52MiB / 128MiB |
| idle | `2026-12-28T13:18:50.893032+00:00` | 0.05% | 19.59MiB / 128MiB |
| cpu-noquota | `2026-12-28T13:19:05.327200+00:00` | 99.96% | 11.69MiB / 128MiB |
| cpu-noquota | `2026-12-28T13:19:10.328782+00:00` | 100.01% | 12.08MiB / 128MiB |
| cpu-noquota | `2026-12-28T13:19:15.425180+00:00` | 99.91% | 12.12MiB / 128MiB |
| cpu-noquota | `2026-12-28T13:19:20.320525+00:00` | 99.84% | 12.29MiB / 128MiB |
| cpu-half | `2026-12-28T13:19:33.707089+00:00` | 49.27% | 11.26MiB / 128MiB |
| cpu-half | `2026-12-28T13:19:38.700259+00:00` | 50.27% | 12.17MiB / 128MiB |
| cpu-half | `2026-12-28T13:19:43.788432+00:00` | 49.42% | 11.95MiB / 128MiB |
| cpu-half | `2026-12-28T13:19:48.701342+00:00` | 49.46% | 12.09MiB / 128MiB |
| memory | `2026-12-28T13:20:02.188476+00:00` | 0.21% | 13.41MiB / 128MiB |
| memory | `2026-12-28T13:20:07.181634+00:00` | 0.19% | 18.59MiB / 128MiB |
| memory | `2026-12-28T13:20:12.276335+00:00` | 0.25% | 23.58MiB / 128MiB |
| memory | `2026-12-28T13:20:17.159619+00:00` | 0.14% | 27.63MiB / 128MiB |
| signal | `2026-12-28T13:20:29.686584+00:00` | 0.05% | 11.18MiB / 128MiB |

Idle samples are not a pure interpreter RSS benchmark; startup, filesystem/cache
accounting, probe overhead and sample timing affect the displayed values. Memory
samples rose while allocation progressed; payload and stats measure different
things. Sparse probes consume resources within the same limits, not outside them.

### CPU work and cgroup throttling evidence

Each cgroup probe ran via `docker exec` on the exact owned container ID using
Python `Path.read_text`, without privilege escalation. It read `cpu.max`,
`cpu.stat`, `memory.current`, `memory.max`, `/proc/self/cgroup` and cgroup-v2 mount
root/location metadata from `/proc/self/mountinfo`. It also confirmed UID/GID
10001. No controller values or mount settings were written.

Observed membership was `0::/`, with a cgroup v2 mount root `/` at
`/sys/fs/cgroup` inside the container namespace. Own-container context and expected
cpu.max values support interpreting these as the container's counters. This does
not prove the absence of tighter ancestor limits. `memory.max` was `134217728`.

Counters below are **last-minus-first sample deltas**, not whole-run totals:

| Run | cpu.max | usage_usec delta | nr_periods delta | nr_throttled delta | throttled_usec delta |
| --- | --- | --- | --- | --- | --- |
| cpu-noquota | `max 100000` | 15180820 | 0 | 0 | 0 |
| cpu-half | `50000 100000` | 7467932 | 150 | 150 | 8570872 |

Positive throttling counter changes in the quota run support observed quota
throttling; configured quota or ~50% stats alone would not establish it. No-quota
counters did not show local throttling during the sampled interval. Counters
include probe activity, and no claim is made about all ancestors or other runs.
Both CPU workloads finished near the same wall duration but completed different
numbers of fixed batches; this is work-rate evidence, not a fixed-task speed test.

- cpu-noquota: `100019` batches, checksum `1752608769`.
- cpu-half: `44295` batches, checksum `3388862465`.

One ordered pair, VM scheduling, probe overhead and cache/host activity limit
comparison. Checksums differ because the number of deterministic iterations
completed differs, not because the arithmetic is nondeterministic.

### Memory behavior and signals

Memory mode logged payload increments from 1 to 16 MiB, then held 16 referenced
chunks until completion. Selected actual logs:

```text
2026-12-28 13:20:00,275 INFO start mode=memory duration_seconds=20.0 max_mib=16
2026-12-28 13:20:16,221 INFO progress mode=memory payload_mib=16.0 ceiling_mib=16
2026-12-28 13:20:20,277 INFO result mode=memory held_payload_mib=16.0 chunks=16
2026-12-28 13:20:20,278 INFO finish mode=memory reason=duration elapsed_seconds=20.003
```

Observed memory was 13.41–27.63 MiB across sparse samples while payload reached
16 MiB. Interpreter/runtime/accounting overhead explains why these are not equal;
no exact overhead attribution or peak-RSS measurement is claimed. Below-limit
completion does not demonstrate the kernel's behavior at limit exhaustion.

For the separate idle signal test, the exact lab label and container identity
were checked before `docker stop --timeout 10 <owned-container-ID>` (20-second
outer timeout). Logs recorded:

```text
2026-12-28 13:20:27,718 INFO start mode=idle duration_seconds=20.0 max_mib=None
2026-12-28 13:20:30,269 INFO finish mode=idle reason=signal elapsed_seconds=2.551
```

Exit 0, reason=signal, and OOMKilled=false support graceful SIGTERM handling in
this idle test; no forced kill was observed. CPU/memory-mode SIGTERM and SIGINT
remain untested. The natural idle/CPU/memory runs logged reason=duration.

### Exit and diagnostic evidence

All runs were inspected while running and after completion, with stored logs
captured before removal. Results:

| Run | Container ID | Exit | OOMKilled | Stored error | FinishedAt UTC |
| --- | --- | --- | --- | --- | --- |
| idle | `0c9ac2bc653a1a59a15f5744b847935a8424d3efdc96a6a677c0b4eecf3e2d6e` | 0 | false | empty | `2026-12-28T13:18:53.956036625Z` |
| cpu-noquota | `e37f7e1fa116d6e71c724605b1b7da479ed445b8773f8a871186fba0de2e4584` | 0 | false | empty | `2026-12-28T13:19:23.334394708Z` |
| cpu-half | `c03178d620eb47183fc21f3038211c50c93f7ab63542e64de655ce97cedbb61e` | 0 | false | empty | `2026-12-28T13:19:51.795948388Z` |
| memory | `1c3cb810b9b1c7c90edb158b0f09f51bd051fdf81914ca59c8a42f243dd946e0` | 0 | false | empty | `2026-12-28T13:20:20.284972888Z` |
| signal | `a8057ca159100ea34a3f18c0f4199982fff0853aced8cb21ed4a5c5d35e5097a` | 0 | false | empty | `2026-12-28T13:20:30.28699542Z` |

Actual observation commands used exact IDs with `docker stats --no-stream`,
`docker inspect`, `docker logs`, and `docker exec ... python -c` for the read-only
cgroup probe. No OOM event or unexplained nonzero exit required troubleshooting.
OOMKilled=false is an observed field, not evidence of tested OOM attribution.

### Scoped cleanup and preservation

Before cleanup, every unrelated baseline entry and each exact KAN-26 target's
name/ID, label, stopped state, exit 0 and OOMKilled=false were checked. Only the
five recorded IDs were removed:

```bash
docker --context desktop-linux rm 0c9ac2bc653a1a59a15f5744b847935a8424d3efdc96a6a677c0b4eecf3e2d6e
docker --context desktop-linux rm e37f7e1fa116d6e71c724605b1b7da479ed445b8773f8a871186fba0de2e4584
docker --context desktop-linux rm c03178d620eb47183fc21f3038211c50c93f7ab63542e64de655ce97cedbb61e
docker --context desktop-linux rm 1c3cb810b9b1c7c90edb158b0f09f51bd051fdf81914ca59c8a42f243dd946e0
docker --context desktop-linux rm a8057ca159100ea34a3f18c0f4199982fff0853aced8cb21ed4a5c5d35e5097a
```

Final metadata inventories matched baseline exactly for seven prior containers,
five networks and four volumes. All fifteen prior image-tag/ID entries remained
unchanged; only `kan26-workload:v1` was added, giving sixteen entries. The image
was retained. KAN-21 volumes, KAN-22 bridge, KAN-23/24 images/data and KAN-25 tags
remained present with captured identities unchanged. Preservation covers metadata,
not protected volume contents or unrelated application health. No network/volume
creation/deletion, prune, UTM change, previous-lab edit, Git staging/commit/push/PR,
or modification of branches/stashes/backups occurred. Root `.DS_Store` was untouched.

### Remaining limitations

No intentional OOM or limit-exhaustion test occurred; such work still needs separate
explicit approval. CPU/memory-mode signals, SIGINT, runtime invalid-argument exits,
other platforms/controllers, prolonged load, host pressure, alternate caps,
OOM-event attribution and vulnerability scanning remain untested. Measurements
are sampled one-session observations with probe overhead; no production-capacity,
repeatable benchmark, guaranteed timing or complete resource-security claim.
