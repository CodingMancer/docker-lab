# KAN-26 — Docker resource management

**Controlled runtime validation completed.** Idle, capped/uncapped CPU,
bounded memory, monitoring, and idle SIGTERM checks passed; all five containers
exited 0 with OOMKilled=false. Only test containers were removed and the image
was retained. See [measurements and limitations](VALIDATION.md); repeat runtime
work requires approval. No intentional OOM test was run.
This standalone standard-library lab does not import or modify earlier labs.

## Workload architecture and guardrails

```text
Docker Desktop Linux VM
  -> isolated KAN-26 container (no network/ports/mounts, non-root)
     -> python workload.py MODE --duration SECONDS
        -> stdout/stderr logs + Docker/cgroup observations
```

[workload.py](workload.py) uses one process with no child processes, worker
threads, recursion, external dependencies, files, or network traffic.

| Mode | Behavior | Bounds |
| --- | --- | --- |
| `idle` (default) | Sleep with concise start/finish logs | Default 20 seconds; sleep checks stop at most every 0.25 seconds |
| `cpu` | Deterministic fixed-width integer arithmetic; progress every ~5 seconds | One CPU-bound Python execution stream; batches of 4096 operations; same deadline |
| `memory` | Allocate and touch bytearray pages incrementally; retain chunks until observation ends | Explicit `--max-mib` required; 1..64 MiB payload; step 1..4 MiB; interval 0.25..5 seconds |

All modes require a finite duration of 0.1..30 seconds. NaN/infinity/out-of-range
values are rejected. Default memory step is 1 MiB once per second; initial
examples use a 16 MiB ceiling with a 20-second observation. Once the ceiling is
reached, references remain live until duration or stop, without further growth.
No delayed-step catch-up bursts occur. `--max-mib` is a **payload** ceiling, not
a promise that total RSS/cgroup usage stays below that amount; Python, the
allocator, page tables and probes add overhead.

SIGTERM/SIGINT set a stop flag. Idle/memory polling and short CPU batches return
to the main function, log `reason=signal`, and exit 0. OS scheduling/throttling can
delay checks; duration is a wall-clock deadline, not a real-time guarantee. A
`MemoryError` produces an error log and exit 1; the kernel may instead kill a
process before Python can catch it. No intentional OOM is implemented or approved.
A fixed iteration sequence is deterministic, but the batch count/checksum reached
within a wall-time window depends on CPU scheduling and is not a cross-run oracle.

The [Dockerfile](Dockerfile) uses version-specific Python 3.12.16 slim-bookworm,
root-owned application files and UID/GID 10001 at runtime, with no packages added.
ENTRYPOINT runs Python directly as PID 1; CMD defaults to idle for 20 seconds.
Resource limits are supplied at `docker run`, not baked into the image.

## Quotas, memory limits, and Docker Desktop

`--cpus=0.5` limits CPU time to approximately half of one logical CPU over quota
periods; it does not reserve/pin a core or mean half of the whole Desktop VM.
Short bursts can occur within a period. A CPU quota generally slows completion
rate; it does not kill the process for using its allowance.

`--memory=128m` is a container memory limit, not reserved memory or an allocation
target. Initial commands also set `--memory-swap=128m` (total memory+swap equal to
the memory limit) to avoid extra swap allowance if supported by the Engine.
Leave the OOM killer enabled. A limit is not an invitation to allocate to it;
use ample overhead below the limit and stop on any unexpected memory pressure.

Earlier read-only preflight reported Desktop Linux ARM64, cgroup v2, 11 CPUs,
and about 7.75 GiB VM memory. Those are historical allocated resources, not current
free capacity or Mac-wide availability. The VM shares host resources with other
applications. Recheck allocation, existing workloads and pressure before a session;
do not change Desktop settings or use all available cores/memory for this lab.

## Approved repeat-session commands

Run from the repository root, after separate build/runtime approval. The
completed commands/results are recorded in VALIDATION.md; these are instructions
for a repeat session. Names and
tag must be unused or explicitly verified as retained KAN-26 resources. Capture
container IDs/states, image-tag IDs, network IDs and volume metadata before/after.
Preserve prior labs, data, unrelated workloads, and root `.DS_Store`.

```bash
docker --context desktop-linux ps -a
docker --context desktop-linux image ls kan26-workload
docker --context desktop-linux network ls
docker --context desktop-linux volume ls
# Build only after approval, with an outer build deadline:
docker --context desktop-linux build -t kan26-workload:v1 kan26-resource-management
docker --context desktop-linux image inspect kan26-workload:v1 --format '{{.Id}} {{.Config.User}} {{json .Config.Entrypoint}} {{json .Config.Cmd}}'
```

Start one experiment at a time; allow natural completion and retain the stopped
container for inspection. Default safety flags are repeated deliberately:

```bash
docker --context desktop-linux run --pull=never -d --name kan26-idle --label lab=KAN-26 --network none --cpus=0.5 --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 idle --duration 20
docker --context desktop-linux run --pull=never -d --name kan26-cpu-half --label lab=KAN-26 --network none --cpus=0.5 --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 cpu --duration 20
docker --context desktop-linux run --pull=never -d --name kan26-memory --label lab=KAN-26 --network none --cpus=0.5 --memory=128m --memory-swap=128m --pids-limit=32 --cap-drop ALL --security-opt no-new-privileges=true kan26-workload:v1 memory --duration 20 --max-mib 16 --step-mib 1 --interval 1
```

The blocks list independent experiments, not permission to launch all at once.
Use an outer observer deadline of 45 seconds per run. Stop and report rather than
leave an unexpected workload running or automatically rerun it. A later approved
no-quota comparison uses a fresh name `kan26-cpu-noquota`, the same CPU command
and other flags, but omits `--cpus`; one execution stream can then approach one
logical CPU, not all 11. This comparison needs explicit session approval.

## Monitoring and troubleshooting

While the selected experiment is still running (example targets CPU-half):

```bash
docker --context desktop-linux stats --no-stream kan26-cpu-half
docker --context desktop-linux inspect kan26-cpu-half --format '{{.Id}} {{.State.Status}} Exit={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}} Error={{json .State.Error}} NanoCPUs={{.HostConfig.NanoCpus}} Memory={{.HostConfig.Memory}} MemorySwap={{.HostConfig.MemorySwap}}'
docker --context desktop-linux logs --tail 30 kan26-cpu-half
# Optional read-only probe inside this owned running test container:
docker --context desktop-linux exec kan26-cpu-half python -c 'from pathlib import Path; print(Path("/sys/fs/cgroup/cpu.max").read_text()); print(Path("/sys/fs/cgroup/cpu.stat").read_text())'
```

A successful inspect confirms **configuration**, not measured throttling.
If the container's cgroup v2 mount exposes its own counters, take two timestamped
`cpu.stat` samples and compute deltas of `nr_throttled` and `throttled_usec` during
CPU work. Increasing values support quota throttling in that interval; `usage_usec`
is accumulated CPU time, not wall time. A zero delta or inaccessible counter is
not proof that no limit exists. Controller delegation, namespace paths, Engine
versions and ancestors can affect visibility. Confirm cgroup ownership/location
before interpreting it; do not mount the host cgroup filesystem, elevate privileges,
or change permissions to obtain readings. These paths were readable in the completed owned-container session, with
`0::/` membership and a cgroup v2 namespace-root mount. Other environments and
future sessions still require path/ownership checks. The Mac's `/sys/fs/cgroup` is not the Docker Linux VM's hierarchy.

`docker stats` is a sampled view with accounting differences from Python's live
payload and may adjust memory usage for cache. On Linux, 100% CPU commonly means
one logical CPU, not all VM CPUs. One sample near 50% does not prove throttling;
record repeated bounded samples with matching limits, workload logs and timestamps.
An `exec` probe also consumes CPU/memory within the container's limits, so keep
probes sparse and account for their overhead. Do not infer long-term behavior
from a short sample, or benchmark unlike hosts as if they were identical.

Normal duration completion and handled signals should exit 0. Invalid arguments
exit 2; Python MemoryError exits 1 if catchable. Exit 137 alone does not prove OOM:
SIGKILL from another cause can produce it. Correlate `State.OOMKilled`, logs, and
bounded lifecycle events; state from a restarted container may hide earlier
failures, so this lab has no restart policy. An unexpected OOM is a failed safety
outcome: stop and investigate; never automatically raise limits or disable OOM
protection. A running container's ExitCode is not a completed-process result.

## Scoped cleanup and limits

After the workload finishes, inspect/log **before** removing its exact verified
container. If a separately approved signal test is needed, `docker stop --timeout
10` should exercise SIGTERM, and exit status must still be checked; do not assume
all stops were graceful. Remove only known session containers, for example:

```bash
docker --context desktop-linux inspect kan26-idle --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}'
docker --context desktop-linux logs --tail 30 kan26-idle
docker --context desktop-linux rm kan26-idle
```

Repeat only for containers actually created in the approved session. Preserve the
image for review. No volume, network, image, cache removal, or global prune is
needed. Compare final inventories against baseline and report any difference
before additional cleanup. Intentional OOM, changed safety caps, or host-pressure
experiments require separate explicit approval and are outside initial validation.

These workloads are educational, not production load generators or capacity
benchmarks. The completed CPU samples were ~100% without quota and ~49–50% at 0.5 CPU;
positive cgroup throttling deltas supported throttling for the capped run. The
16 MiB payload run sampled 13.41–27.63 MiB container usage, illustrating overhead
and sampling differences. These are one-session observations, not benchmarks.
Memory-limit configuration and below-limit behavior were verified; deliberate
limit exhaustion/OOM enforcement was not. CPU/memory-mode signal interruption,
other platforms, host-pressure tests and intentional OOM remain untested. The version-specific base tag is mutable;
record the resolved digest/platform later. No dependency lock/install is needed.

- [Docker resource constraints](https://docs.docker.com/engine/containers/resource_constraints/)
- [Docker stats](https://docs.docker.com/reference/cli/docker/container/stats/)
- [Cgroup v2 CPU interface](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html)
