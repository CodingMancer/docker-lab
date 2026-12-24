# KAN-19 — Exercise Evidence and Acceptance Review

## Scope and evidence sources

**Latest status:** December 24, 2026 operator-reported manual Ubuntu health
verification satisfies the current-health criterion. Earlier Codex SSH failures
below remain historical observations; their difference from manual connectivity
is unexplained. See the final manual-verification section for results and limits.

This is an acceptance review, not ticket closure or proof of independent mastery.
The criteria below come from [the project plan](project-plan.md). Learn → Demonstrate
→ Practice → Review includes the conversational evidence below; further practice
is not assumed complete.

Evidence labels:

- **Recorded read-only verification:** selected Docker context/platform, relevant local
  images, and inspection/log queries of only the four named exercise containers.
- **Prior Codex session:** authorized Exercise 3/4 execution and immediate CLI status,
  plus the earlier Alpine manifest/pull verification. These observations were in the
  chat/tool record and are consolidated into repository documentation here.
- **Operator-reported:** original hello-world run/inspection/removal, prior installation
  assessment/inventory, and preservation of unrelated resources.
- **Conversational learning evidence:** learner-review outcomes supplied by the
  operator from a ChatGPT conversation. They show explanation and clarification,
  not independent command execution or complete mastery.
- **Previously documented:** the repository already contained learning plans/exercises,
  but not the detailed outcomes below. The Ansible repository separately records
  historical operator acceptance. Neither document alone proves current runtime state.

No container lifecycle action, download, cleanup, installation, VM access or protected
resource inspection was performed during this review. Raw environment/configuration
values and unrelated workload contents are omitted.

## Verified environment and resource scope

The follow-up read-only baseline verifies desktop-linux, Engine 29.10.2, Linux
ARM64 (aarch64), and overlayfs storage. hello-world:latest and alpine:3.21 are local
linux/arm64 images, with short IDs 8c1bdbe92e92 and bc21487101ae. Alpine's inspected
size is approximately 12.8 MB; hello-world approximately 17 kB. Image size reporting
can differ from Docker's displayed disk/content usage.

| Baseline observation | Technical conclusion | Boundary |
|---|---|---|
| Docker resource allocation | CPU and memory allocations were inspected | Allocation is not free memory or spare CPU capacity; exact figures omitted |
| Host filesystem | Available space was observed on the checkout filesystem | This is not free capacity inside Docker's virtual disk; exact figure omitted |
| Aggregate Docker storage/inventory | Images, containers, volume and build cache were present; aggregate container count showed none active at that snapshot | Unrelated object names, counts and sizes omitted; no contents inspected and no cleanup authorized |
| Network drivers | Bridge, host and null types were present | High-level inventory only; host driver existence does not mean exercises use it |
| Exercise bindings | No published ports or mounts; default bridge | No exercise host-port allocation was required |
| Selected Mac TCP listeners | No listeners observed on the selected lab/example ports | Time/permission-limited snapshot, not a reservation or Ubuntu/firewall/routing assessment |

Reclaimable storage is not permission to prune. Free daemon RAM/CPU, Docker virtual-
disk headroom, full firewall/routes/subnet-overlap checks and the original installation/
access decision record remain unverified. Do not infer safe capacity for a larger
workload from these observations. No private IPs, endpoints, paths or listener-process
identities are recorded. A future Ubuntu Docker host requires its own baseline.

All four selected containers are stopped, with no stored error or OOMKilled flag.
Inspection shows no mounts or published ports, privileged=false, restart policy=no,
and the existing default bridge network. No new network is claimed or required.
Unrelated protected workload contents were not inspected; preservation means this review did
not act on them, not that their application health was independently tested.

## Exercise outcomes

| Exercise | Evidence and outcome | Verification boundary |
|---|---|---|
| 1: original short-lived container | Operator reports hello-world success, logs/exit inspection and original-container removal. hello-world image retention is verified now. | Original removed instance and exact original CLI status cannot be reconstructed from current Docker state. No rerun needed just for evidence. |
| 2: retained stopped inspection | kan19-inspect, hello-world, exited/0, empty stored error; retained greeting logs retrieved now. Short ID 3d5ae2ce89f2. | Creation/earlier inspection was operator-reported; current stored state/logs are directly verified. |
| 3A: deliberate success | kan19-exit-success, alpine:3.21, exited/0; logs: KAN-19 success test; empty stored error; retained. Short ID 6fb245464e7b. | Current state/logs verified; immediate Docker CLI status 0 was captured by the prior authorized Codex session. |
| 3B: deliberate failure | kan19-exit-failure, alpine:3.21, exited/7; logs: KAN-19 failure test; empty stored error; retained. Short ID 8584ef3e5a21. | Current state/logs verified; immediate CLI status 7 was captured previously. Intentional process failure, not an observed startup error. |
| 4: detached lifecycle | kan19-detached created detached, inspected running, gracefully stopped, started as the same instance, inspected running and stopped again. Both recorded stops exited/0. | Full sequence and ID comparison were captured in the prior Codex session. Current stopped/0 state, same ID and accumulated logs corroborate it; stopped state alone cannot prove the complete historical sequence. |

Exercise 3 shell payloads were `printf "%s\n" "KAN-19 success test"; exit 0` and
`printf "%s\n" "KAN-19 failure test"; exit 7`, executed with sh -c and --pull=never.
Their CLI stderr was empty. Both logs queries succeeded. Application failure was
intentional; no Docker malfunction is inferred from exit 7.

Exercise 4 retained ID:

```text
54550c4e80e6d04f0a1090d84d641c3a107ebce8be80ae59a46ab3917c5ccae8
```

Its main process was a shell with TERM/INT handling, startup output and at most
300 iterations of one-second sleeps. The shell handled TERM by logging and exiting 0.
The bounded natural-completion path was not tested. Starting reused the object but
created a new process; it was not pause/resume. Logs contain this sequence:

```text
KAN-19 detached process started; maximum runtime approximately 300 seconds
KAN-19 TERM received; exiting cleanly
KAN-19 detached process started; maximum runtime approximately 300 seconds
KAN-19 TERM received; exiting cleanly
```

Both stop commands succeeded. The CLI warned that --time is deprecated in favor of
--timeout; this did not prevent graceful termination. Future reviewed stop examples
should use the supported --timeout option. No new stop is needed for this review.

## Conversational learning review

The operator supplied the following ChatGPT review outcomes. This is conversational
learning evidence, not a transcript independently observed by Codex, a new command
execution record, or proof of complete mastery.

| Concept | Initial reasoning / clarification needed | Understanding reported after review |
|---|---|---|
| Images vs containers | Initially assumed files could transfer automatically depending on image creation time | Container filesystem changes do not automatically modify an image. Files deliberately included in a newly built image are available to instances created from it. |
| Stop/start | Correctly identified reuse of the container; initially compared it with hibernation | Main process restarts, while the container writable filesystem persists; this is not process-memory resumption. |
| Exit codes | Recognized nonzero as a possible process failure; needed clarification about what code 1 means | Code 1 does not identify a precise cause; logs are a useful first diagnostic observation alongside command/state evidence. |
| Visibility | Correctly distinguished stopped from deleted when absent from docker ps | docker ps -a includes stopped instances. |
| Removal and persistence | Correctly identified rm as removal and inferred permanent container deletion. Initially uncertain about restart, then reasoned that the same image could create another instance while the original could not be restarted. | With guidance: docker rm removes the container and its writable filesystem; docker start needs an existing instance, while docker run creates and starts a new one from an image. Reusing the image or name does not recover deleted container data. External volume or bind-mount data may survive container removal. |

Next review should ask for a fresh explanation or prediction without prompting,
especially image content boundaries and process restart versus filesystem persistence.
No new Docker action is needed for that discussion. Do not present clarified
understanding as fully unaided reasoning or claim independent execution of Codex-run
Exercises 3/4.

## Acceptance-criteria evidence matrix

Statuses describe the complete criterion, not merely whether an associated command ran.

| Original criterion (shortened) | Classification | Evidence / remaining requirement |
|---|---|---|
| Goals, architecture, boundaries and later scope reviewed | Partially complete | Documentation and technical review exist; final operator acceptance is pending. |
| Concepts explained in the operator's own words | Complete with operator-reported evidence | Conversational review covers image/container, stop/start, exit codes, visibility and removal/persistence distinctions with clarifications recorded above; not independent execution or complete mastery. |
| Sanitized host/resource/network/workload assessment recorded | Partially complete | Context/platform/version, selected images, allocation, aggregate storage and targeted Mac port observations verified; daemon free capacity, original access record, route/firewall/subnet assessment remain limited. |
| Installation/access/image choices explicitly approved | Partially complete | Alpine download and Exercise 3/4 commands were explicitly authorized; original installation/access decision record is not present. No reinstall is proposed. |
| Existing installation inspected or approved installation recorded | Complete with verified evidence | Prior successful runs and current daemon/image queries demonstrate usable installed Docker/ARM64; this review did not install it. |
| Compatible container operated; logs/state/exit recorded | Complete with verified evidence | Exercises 2–4 current observations and prior authorized Codex execution; original hello-world work operator-reported. |
| Stop/start/removal explained with applicable evidence | Complete with operator-reported evidence | Guided conversational review now covers stop/start, removal and persistence. Prior Codex lifecycle observations and operator-reported original removal support the behavior; no new independent hands-on removal or persistence test is claimed. |
| Named test cleanup and retained resources documented | Complete with operator-reported evidence | Original removal reported; later four containers intentionally retained per explicit instructions; hello-world/Alpine images retained and currently verified. Full-host cleanup is neither needed nor authorized. |
| Existing lab healthy, no unintended service/port changes | Complete with operator-reported evidence | December 24, 2026 manual SSH verification reports all seven health checks passed; selected Docker exercises have no published ports/mounts. This is snapshot evidence, not a configuration-drift audit or Codex-executed Ubuntu verification. |
| Results/limitations reviewed through Git/Jira workflow | Partially complete | PR #1 open; its description still says planning-only/no runtime testing. New local evidence and final operator review are not yet published. Jira was not accessed or changed. |

## Existing Linux/Ansible lab evidence

The source project's [KAN-17 audit](https://github.com/CodingMancer/infra-lab-ansible/blob/main/docs/KAN-17-audit.md)
contains operator-reported existing-VM acceptance: app/monitoring unchanged runs,
healthy website/API, passing immediate/scheduled checks, and site.yml
ok=34 changed=3 failed=0 with only temporary validation-workspace changes.
This is historical evidence, not a current post-Docker health check or fresh-host
reproducibility test. No VM connection or disruptive check was performed here.

### Historical Codex access attempts

Before the December 24 manual verification, local UTM presence was confirmed but
an initial status query failed and another did not return; only that query was
cancelled. No VM lifecycle operation was performed. Later operator confirmation
established that the VM was running. Existing inventory/key settings and matching
local trust records were reviewed without exposing their values.

Codex then attempted SSH with strict host-key verification and automatic updates
disabled. Attempts, including one to the console-confirmed corrected address, failed
before authentication/remote execution with No route to host (transport status 255).
No new keys were accepted, existing keys replaced, privileges escalated or network
settings changed. The private inventory was not updated because its verification
prerequisite had not succeeded. No approved remote health command completed in
those Codex attempts; they do not establish that the VM or services were unhealthy.

The later [operator-reported manual verification](#operator-reported-manual-ubuntu-health-verification--december-24-2026)
supersedes the earlier pending-health assessment. The reason manual SSH succeeded
while Codex attempts failed remains unverified; no networking/sandbox cause or
host-key fault is inferred. Prior local trust records alone did not establish a
server-key handshake on failed connections.

### Approved manual health-check reference

These are the seven reviewed commands subsequently reported as executed by the
operator on Ubuntu, not by Codex. They are references, not new execution approval:

```bash
systemctl is-active nginx infra-lab-app.service infra-lab-health.timer
systemctl is-enabled nginx infra-lab-app.service infra-lab-health.timer
systemctl list-timers infra-lab-health.timer --no-pager
systemctl show infra-lab-health.service --property=Result --property=ExecMainStatus --property=ActiveState
curl --fail --max-time 5 http://127.0.0.1/
curl --fail --max-time 5 http://127.0.0.1/api/health
journalctl -u infra-lab-health.service --since today --no-pager -n 20
```

An inactive completed oneshot can be normal. Inspect response content, not just curl
return status; a last service result can be historical. Journal access may be limited;
do not escalate without approval. SSH/HTTP can generate normal logs. See the manual
results below for the actual reported health evidence and its limits.

## Concise read-only verification reference

These are targeted query examples, not an instruction to rerun completed labs.
Replace CONTAINER_NAME only with one of the four approved exercise names.

```bash
docker context show
docker --context desktop-linux image ls alpine
docker --context desktop-linux image ls hello-world
docker --context desktop-linux container inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.State.Error}}' CONTAINER_NAME
docker --context desktop-linux logs --tail 20 CONTAINER_NAME
```

Logs/status are evidence, not automatic interpretation: exited can be expected;
empty stored error does not prove application success; retained previous logs can
span starts. Keep raw inspection environments/mount details out of public notes.

## Cleanup recommendation — approval required later

Keep all four containers stopped and retained for review now. After the operator
has reviewed evidence, submit exact named targets for separate removal approval:
kan19-inspect, kan19-exit-success, kan19-exit-failure and kan19-detached. Reconfirm
target identity/state before an approved removal. Leave hello-world and Alpine
images in place unless image removal is separately approved; retain all unrelated
images, networks and volumes. Never prune or use wildcard/forced deletion.
No cleanup is required merely to make the host look empty.

## Learning connections and final recommendation

- Linux: a process can exit successfully; recorded codes/logs need command context.
- systemd: inactive after a oneshot resembles normal short-lived container completion;
  enabled state is not the same as a running process. Do not assume systemd is in Alpine.
- Nginx: later networking can separate host ports, container ports and loopback, then
  trace /api/health to Python /health without editing the working lab.
- Ansible: declarative host state differs from image packaging and process lifetime.
  Both need evidence beyond a command's successful return.

Ready for final evidence/learning review, not automatic completion. Guided learning,
removal/persistence review and December 24 manual Ubuntu health have operator-reported
evidence in the matrix. Review baseline limitations, the original access-decision
record and final scope acceptance, or explicitly agree any deferral. Retained resources
are intentional, not an unauthorized cleanup task. Networking, volumes, Dockerfiles
and Compose remain later work and should not expand KAN-19 unnecessarily.

## Git/PR review

Branch: feature/KAN-19-docker-fundamentals. PR #1 is open against main and still
contains the original planning-only validation/next steps. Do not rewrite history.
After content review, deliberately stage only intended Markdown, inspect cached diff,
commit with a KAN-19 prefix, push the approved branch and update the PR evidence.
These are recommendations only. Exclude the local .DS_Store development artifact.
No staging, commit, push, merge, PR update or Jira action was performed by this review.

## Operator-reported manual Ubuntu health verification — December 24, 2026

The operator reports successfully connecting from the Mac through SSH and manually
executing all seven approved read-only checks. These are operator-reported manual
observations, not Codex-executed checks or independently reviewed raw transcripts.

| Approved check | Operator-reported observation |
|---|---|
| systemctl is-active | nginx, infra-lab-app.service and infra-lab-health.timer each returned active. |
| systemctl is-enabled | All three units returned enabled. |
| systemctl list-timers | infra-lab-health.timer showed recent activation and an upcoming run, approximately one minute apart. |
| systemctl show health service | Result=success; ExecMainStatus=0; ActiveState=inactive, consistent with a completed oneshot service. |
| Local Nginx request | Expected Infrastructure Lab HTML returned without curl errors. |
| Local /api/health request | Returned {"status": "healthy"} without curl errors. |
| Health-service journal | Successful monitoring executions at approximately 16:06, 16:07 and 16:08, each reporting active services, HTTP 200 and successful completion. Time zone was not supplied and is not inferred. |

The operator also reports the Ubuntu network interface was UP, Mac-to-VM ping had
0% packet loss, and SSH login succeeded. No private addresses, login identifiers,
keys or raw journal hostnames are recorded. Numeric HTTP 200 is reported by the
monitoring journal; the manual curl observations establish expected bodies and no
reported curl error, not separately captured numeric status output or return codes.

Codex's separate SSH attempts failed with No route to host. The reason manual
SSH worked while those attempts failed remains unverified; neither a host-key
problem nor a particular networking/sandbox cause is established. The manual
report does not retroactively validate a server key for those failed attempts or
change the private inventory. Historical failure sections above remain accurate
for their original attempts, rather than current statements of lab unavailability.

The existing-lab-health acceptance criterion is now Complete with operator-reported
evidence. This is point-in-time health evidence, not proof of continuous availability,
all configurations unchanged, fresh-VM reproducibility or interrupted-run recovery.
The earlier resource/capacity/network-baseline limits and original installation/access
decision-record gaps remain. Final scope acceptance and Git/PR review/publication
are still pending; this update neither completes nor closes KAN-19 automatically.
No commands, infrastructure actions or Git/Jira changes were performed to record
this supplied evidence.
