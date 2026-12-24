# KAN-19 — Next Hands-On Session Checklist

Use [Exercises 1–4](exercises.md) with Learn → Demonstrate → Practice → Review.
No Docker commands were run to prepare this checklist. Solutions remain separate.

## Progression review

Exercise 1 is a brief discussion of the already-reported hello-world work; do not
recreate it for evidence. Exercise 2 adds retained-object inspection, exercise 3
adds deliberate result comparison, and exercise 4 adds process lifetime and instance
reuse. Different questions justify each step. Do not repeat pulls or inventory
unnecessarily: reuse approved information/images where suitable. Exercise 2's
observations can serve as exercise 3's success comparison if the command and actual
exit result are known; otherwise record the gap rather than invent an outcome.

## Before execution — stop if any item is uncertain

- [ ] Explain Exercise 1 in your own words; missing exact output remains unknown.
- [ ] Confirm approved host/context/daemon and access method. Mac CLI location alone
      does not identify the Linux host. No installation or permission change implied.
- [ ] Review available CPU/RAM/disk and retained lab resources using existing evidence
      first; get approval for genuinely missing read-only observations.
- [ ] Agree an available native-compatible image/reference, its command behavior,
      unique lab names, resource limits and bounded runtime. New pulls need approval.
- [ ] Confirm names do not conflict and resources are yours. unrelated workloads and
      Ansible resources are entirely out of scope, including their contents.
- [ ] No ports, mounts, custom networks, restart policies, privileged mode, socket
      access or host networking. These exercises require no host-port allocation.
- [ ] Approve exact run/stop/start actions before execution. Removal of any resource
      needs explicit approval; retain stopped exercise evidence until then.

## Exercise 2 — Retain and inspect a stopped instance

- **Learn:** review [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)
  and [logs](https://docs.docker.com/reference/cli/docker/container/logs/).
- **Attempt independently:** predict the approved short-lived command's lifetime;
  choose how to run it with a unique name and retain the instance, then find its
  state in running-only versus all-container views. Select your own focused queries.
- **Collect:** image/reference, lab name/ID, configured command, predicted versus
  actual status, exit code, State.Error, and a small sanitized output excerpt.
- **Verify success:** explain how those observations agree or disagree without
  treating absence from one view as evidence of removal. No cleanup required here.
- **Hints:** check name/context, automatic-removal choice, and main-process lifetime.
  Empty output is a clue to investigate, not sufficient failure evidence.
- [ ] Review explanation before advancing; mark only after an actual attempt.

## Exercise 3 — Compare controlled exit outcomes

- **Learn:** review [running containers and exit status](https://docs.docker.com/engine/containers/run/).
- **Attempt independently:** propose a successful and an intentionally nonzero
  short-lived command for an approved shell-capable image. Predict their behavior
  before requesting execution approval. Reuse Exercise 2 evidence where appropriate.
- **Collect:** approved commands, predicted/actual process exit codes, stored error,
  CLI error/result and relevant logs for the named instances. Do not record secrets.
- **Verify success:** explain which result belongs to the application versus a
  possible Docker creation/start error; support your conclusion with observations.
- **Hints:** compare configured commands and timestamps, not just state labels.
  A nonzero result has context; do not diagnose OOM or daemon failure from it alone.
- [ ] Review reasoning; do not introduce network or storage changes to fix this test.

## Exercise 4 — Detached lifetime and same-instance stop/start

- **Learn:** review [detached execution](https://docs.docker.com/reference/cli/docker/container/run/),
  [stop](https://docs.docker.com/reference/cli/docker/container/stop/) and
  [start](https://docs.docker.com/reference/cli/docker/container/start/).
- **Attempt independently:** first predict what detachment changes. Propose a bounded,
  low-resource long-running command with observable startup output. After approval,
  inspect its named instance, stop/start that instance, and investigate each transition.
- **Collect:** prediction, exact instance ID, state/timestamps and output before and
  after transitions, actual stop result, and remaining questions. No restart policy.
- **Verify success:** explain process lifetime separately from terminal attachment
  and demonstrate from recorded identity whether you reused or replaced the instance.
- **Hints:** consider PID 1, the configured command, signal handling and whether
  the process ended before you queried it. Stop/start is not pause/resume.
- [ ] Review the explanation and submit a separate named cleanup proposal if needed.

## End-of-session review

For each exercise: prediction → observation → explanation → next question. Note
what was attempted versus only discussed; do not mark mastery or KAN-19 completion
automatically. Record retained resources and proposed cleanup without touching other
workloads. A new attempt is useful only if it answers an unresolved question.

Later connections: compare exit codes and stdout/stderr with Linux processes and
the systemd oneshot health service; distinguish Docker start from systemd enable.
After lifecycle foundations, trace Nginx/Python HTTP networking in an isolated lab.
Compare Docker image packaging with Ansible host configuration and changed-task
reporting. None of these connections requires modifying the existing Ansible lab.


## Recorded session outcomes

See [KAN-19 evidence and acceptance](kan19-evidence.md) for Exercises 1–4 outcomes.
Execution evidence does not mark the operator's explanation checklist complete.
Do not rerun completed lifecycle actions simply because this practice document
retains its reusable prompts. Later exercises remain unperformed proposals.
