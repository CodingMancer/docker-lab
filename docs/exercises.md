# Progressive Docker Exercises

Workflow: **Learn → Demonstrate → Practice → Review**. These are practice
instructions; consult the evidence record for completed runtime observations. Do them yourself only within approved runtime scope.
Use existing evidence before repeating work. Keep [solution notes](exercise-solutions.md)
closed until after an attempt; they are not an automatic execution script.

Use the concise [next-session checklist](session-checklist.md) for Exercises 2–4.

## Common boundary and evidence card

Confirm the intended context/daemon and an approved resource budget first. Use a
unique disposable name per exercise, no unrelated workload resource or existing lab
file/mount, no privileged/socket/host-network access. New images, runtime changes,
published ports, volumes and removal require explicit approval; no broad cleanup.
Stop if ownership or target is unclear. No exercise requires changing a host firewall.

For each attempt record: prediction → selected resource/image reference → approved
action → sanitized observation → explanation → question remaining → cleanup approval
and disposition. Do not mark complete from reading expected behavior.

## 1. Explain the already-completed short-lived container

- **Objective:** distinguish an image, an instance and normal process completion.
- **Prerequisites:** the operator's hello-world observations; no container needs recreating.
- **Read:** [images/containers](fundamentals.md), [Docker run](https://docs.docker.com/reference/cli/docker/container/run/).
- **Task:** sketch its image-to-removed lifecycle. Explain what the log and exit
  inspection established and what information is no longer available after removal.
- **Expected:** a successful greeting program finishes rather than remaining running;
  the image can remain after its container is removed.
- **Verify:** explain run vs start and process success vs ongoing service health.
  Mark missing remembered output as unknown instead of fabricating it.
- **Hints:** distinguish the program's intended lifetime from Docker daemon health.

## 2. Retain a stopped lab instance for observation

- **Objective:** connect ps, logs, inspect and exit status without automatic cleanup.
- **Prerequisites:** exercise 1 explanation; approval for a fresh named instance using
  a reviewed available image/short-lived command and capacity limits.
- **Read:** [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/),
  [logs](https://docs.docker.com/engine/logging/).
- **Task:** predict the result, run your approved short-lived command, and find its
  instance using both running-only and all-container views. Compare its log and state.
  Do not remove anything as part of this attempt.
- **Expected:** an exited instance may be absent from the running view but present
  in the all view; its stored state/logs remain inspectable.
- **Verify:** record status, actual exit code, any State.Error and explanation. Empty
  logs alone do not prove failure. Propose cleanup separately for explicit approval.
- **Hints:** check which object name and view you queried before assuming it vanished.

## 3. Controlled exit-code practice

- **Objective:** separate intentional process failure from Docker infrastructure failure.
- **Prerequisites:** exercise 2; approved shell-capable native image and two disposable
  commands, one intended to succeed and one intentionally returning nonzero.
- **Read:** [run exit status](https://docs.docker.com/engine/containers/run/).
- **Task:** predict each state/code, execute only approved commands, then compare
  process exit, CLI result, stored error and output. Retain evidence before cleanup.
- **Expected:** both can end as exited; their result codes differ. A command/image
  lookup problem is different from a program intentionally returning a failure code.
- **Verify:** identify which layer failed without treating every nonzero as an outage.
- **Hints:** the configured command, not the Exited label alone, supplies meaning.

## 4. Detached process, stop and start

- **Objective:** understand terminal detachment versus process lifetime and instance reuse.
- **Prerequisites:** exercises 1–3; approval for a bounded, low-resource long-running
  command in a reviewed image, with an observable startup message and end condition.
- **Read:** [detached execution](https://docs.docker.com/reference/cli/docker/container/run/),
  [exec](https://docs.docker.com/reference/cli/docker/container/exec/).
- **Task:** predict whether -d keeps a short-lived program alive. Then use the
  approved long-running instance to observe running state, stop it, and start the
  same instance. Do not add a restart policy. Avoid exec until state is understood.
- **Expected:** detached is not daemonization of an already-finished command; start
  reruns the configured command in the same instance, not a paused process snapshot.
- **Verify:** compare instance ID, state and new timestamps/output across stop/start.
  Exit code after a stop can depend on signal handling; record it rather than assume.
- **Hints:** ask whether PID 1 is still running and what signal behavior it has.

## Later exercises — separate scope approval, not KAN-19 blockers

| Exercise | Objective / prerequisites | Practical task and expected observations | Verification / hints / reading |
|---|---|---|---|
| 5. Isolated HTTP networking | Understand host/container loopback and port mapping; exercise 4, reviewed HTTP image and free port/bind approval | Predict the request path, then publish only an approved loopback host port. No host port 80/8000 reuse. Server must bind a reachable container interface. | Compare host curl, inspect mapping and status/body; check caller's location and bind address before firewall changes. [Publishing](https://docs.docker.com/engine/network/port-publishing/) |
| 6. Disposable volume | Distinguish writable layer from persistent volume; lifecycle understanding, explicit approval for new named storage | Write a non-sensitive marker into an approved disposable volume, then predict persistence across an approved replacement instance. Keep existing storage untouched. | Verify only your marker persists; removal of instances and volume requires separate approval. A mount must be on the intended path. [Volumes](https://docs.docker.com/engine/storage/volumes/) |
| 7. Python Dockerfile | Connect build context, image and app; lifecycle/networking prerequisites, source-copy/build approval | Reuse a separate MIT-0 app copy, preserve endpoints and adapt container binding. Predict rebuild needs and inspect the resulting image. | Verify /health JSON and 404 behavior, non-root runtime and no source-lab modifications; distinguish EXPOSE from publish. [Build concepts](https://docs.docker.com/build/concepts/dockerfile/) |
| 8. Compose and proxy | Describe multiple related resources; exercises 5–7, user-defined networking/proxy understanding, config review | Express an isolated Python/Nginx environment declaratively, predicting service DNS, /api/health rewriting and cleanup scope before execution. | Validate config and request path, then explain differences from manual CLI. No down -v or unrelated project operations. [Compose introduction](https://docs.docker.com/compose/intro/compose-application-model/) |

## Review and connections to the existing infrastructure lab

After each early exercise, explain the outcome in your own words before advancing.
Relate container exit codes/logs to the Bash/systemd health-service result, but do not
assume systemctl runs inside a minimal container. Networking later connects to the
loopback Python backend and Nginx prefix rewriting. Dockerfiles introduce repeatable
packaging; Ansible manages host configuration—different scopes. Compose can follow
manual multi-container understanding; it is not needed to finish KAN-19.


## Recorded session outcomes

See [KAN-19 evidence and acceptance](kan19-evidence.md) for Exercises 1–4 outcomes.
Execution evidence does not mark the operator's explanation checklist complete.
Do not rerun completed lifecycle actions simply because this practice document
retains its reusable prompts. Later exercises remain unperformed proposals.
