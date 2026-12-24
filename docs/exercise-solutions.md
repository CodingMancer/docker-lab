# Separate Exercise Solutions and Review Notes

Open only after attempting [the exercise](exercises.md). These notes explain the
reasoning, not proof you completed anything. They grant no runtime/removal approval.
No real host addresses, IDs, image choices or resource limits are supplied here.

## 1. Short-lived container

Image is the reusable package; run creates a new instance. hello-world's main
program prints and exits. A stopped instance is not a stopped Docker daemon.
Its inspected exit status and logs were evidence of that invocation, not future
availability. Removal deletes the instance, while the downloaded image can remain.
The operator summary did not supply exact output/code/digest, so these stay unknown.

## 2. Running versus stopped

After the approved run, compare `docker ps` and `docker ps -a`. Query only the exact
lab instance. `docker container inspect --format '{{json .State}}' CONTAINER_NAME`
and `docker logs --tail 30 CONTAINER_NAME` are focused observation examples; logs can
still be sensitive. If absent from both views, check context, name and whether it
was auto-removed before proposing a rerun. Do not inspect unrelated protected workload contents.

Expected reasoning: the main process ended, so it no longer appears in the running
view; the retained object still has state. Submit its exact proposed removal target
for approval separately. No bulk delete is needed.

## 3. Exit status

A shell-capable reviewed image could run a simple print then exit 0, and another
print then exit 7. Choose commands with the operator before running them. These
would be deliberate outcomes, not evidence of broken Docker. Inspect each recorded
State.ExitCode and State.Error; compare with CLI stderr if creation/start failed.
Differentiate run-level failures from application codes using the official reference.
No OOM/signal/failure cause should be inferred from a number without other evidence.

## 4. Detached stop/start

Use an approved bounded command that prints its start then remains alive for a
known interval. -d returns control to the terminal; it does not prolong PID 1.
Record the named instance's ID, stop only that approved instance, verify its stopped
state, then start that same ID/name. Updated start time with the same ID shows
instance reuse. Re-running docker run would create another object (or conflict with
the name). Restarting reruns its command, not the old process's execution point.
Ask separately before removal; keep evidence first. No automatic restart policy is needed.

## 5–8. Later review checkpoints

- Networking: host loopback is not container loopback. A server bound only to
  container 127.0.0.1 is not normally reachable through a bridge published port.
  Validate the target context, chosen host binding and HTTP response before edits.
- Volumes: persistence depends on writing into the mounted path. Removing an instance
  does not by itself prove the named volume was removed. Never test with existing data.
- Dockerfile: use a separate application copy and small reviewed context, preserving
  license provenance. Rebuild when copied source changes; bind Python to container
  0.0.0.0 while limiting host publication. Existing Ansible app stays unchanged.
- Compose: understand each service's command, DNS target, ports and storage before
  translating manual operations. Config validation does not prove runtime readiness.
  Exercise project ownership must be explicit before any stop/down/removal.

Full later implementations should be designed only when their prerequisite exercises
and separate scope are approved. This avoids making a first fundamentals workbook
an unreviewed deployment recipe.
