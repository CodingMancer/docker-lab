# KAN-19 — Docker Environment Assessment & Fundamentals

## Status and purpose

**Exercises 1–4 now have consolidated evidence.** See the
[acceptance matrix and outcomes](kan19-evidence.md) for current read-only verification,
prior Codex execution and operator reports. Guided learning and manual Ubuntu health reviews are recorded as operator-reported
evidence; final scope acceptance remains pending. The matrix, not the unchecked
original criteria list below, records completion status.
The [root roadmap](../project-plan.md) describes the broader project. This plan
scopes the first ticket; [fundamentals](fundamentals.md) explains the concepts.

Learn to distinguish images, containers and VMs; inspect an approved environment;
and eventually demonstrate one disposable container's lifecycle safely. The existing
[Ansible Infrastructure Lab](https://github.com/CodingMancer/infra-lab-ansible)
must keep running unchanged. KAN-19 is not application migration or deployment automation.

## Scope and learning milestones

| Milestone | Intended evidence | Current status |
|---|---|---|
| Explain the model | Describe image vs container, shared kernel and lifecycle | Guided conversational review completed per operator; not independent mastery |
| Assess proposed host | Sanitized architecture, OS, resources, ports and workload baseline | Context/ARM64 and bounded resource/port observations verified; full capacity/network baseline incomplete |
| Review installation/access | Installation/access reviewed without unnecessary changes | Working daemon/context verified; original installation/access decision record incomplete |
| Demonstrate lifecycle | Reviewed image; run, inspect, logs, exit status, targeted removal | Exercise 3/4 execution recorded; retained state/logs verified; original removal operator-reported |
| Record observations | Expected vs actual results, resource use and remaining questions | Exercise evidence, guided learning and December 24 manual health results recorded; final acceptance pending |

Later tickets cover Python image builds, published ports, isolated Nginx networking,
then Compose. CI/CD, Kubernetes and automated deployment are outside KAN-19.

## Initial architecture

```text
Operator on approved Docker host
    |
    v
Docker CLI -> Docker daemon -> one disposable container from a reviewed image
    |                              |
    +---- inspect / logs / state ---+
                                   |
                              stop / remove

Existing Ansible services: outside the container exercise; unchanged
```

This diagram describes the intended exercise boundary; it does not establish the
selected daemon location. Continue without host-port
publishing, mounts or a custom network. CLI access to a daemon does not mean the
container runs on the operator's laptop; verify the active Docker context first.

## Prerequisites and resource assessment

Record which host/context was assessed; do not reinstall a working setup merely
because the original plan anticipated installation. A separate Ubuntu Server 24.04 ARM64 VM offers
better separation if the machine has capacity. Sharing the existing VM requires
explicit approval: Docker installation can change daemon/service and network state.
Docker Engine supports ARM64; review the official [Ubuntu installation prerequisites](https://docs.docker.com/engine/install/ubuntu/).
No installation commands are included in this planning ticket document.

Use existing observations first; collect only genuinely missing evidence after approved access:

| Area | What to establish | Why it affects the plan |
|---|---|---|
| Host identity | Intended VM, Ubuntu release and ARM64 architecture | Avoid installing on the Mac or wrong VM |
| Capacity | Free RAM/disk, CPU availability, existing workload use | VM plus container/image overhead must fit |
| Existing software | Docker/runtime packages, daemon state and configured contexts | Avoid competing installations or wrong daemon |
| Networking | Listeners, routes, firewall configuration and network ranges | Detect port/subnet conflicts before adding Docker networking |
| Existing lab | Nginx/app/timer state and website/API baseline | Preserve behavior and recognize regressions |
| Access and downloads | Approved sudo/access model, registry reachability, image architecture | Avoid unsafe privilege changes and incompatible images |

Do not invent resource measurements or choose universal CPU/RAM limits. Start with
one lightweight native ARM64-compatible image, record its tag/digest, and agree
resource/log/disk limits after assessment. Avoid AMD64 emulation for this first lab.
Images, container writable layers and logs consume storage even with small workloads.

## Safety boundaries

- Do not edit, mount, replace or stop the Ansible-managed app, Nginx or health units.
- Do not change SSH, firewall, routes or accounts as an incidental exercise step.
- Do not expose the Docker daemon, mount its socket, use privileged containers,
  host networking or unnecessary host filesystem access.
- Do not grant Docker administrative access casually; agree the access model first.
- No ports need publishing for the first disposable-container exercise. Host ports
  80 and 8000 already have roles in the existing lab. Any future example port such
  as 18000 must be checked for availability; it is not reserved by this plan.
- When future HTTP publishing is approved, review explicit host binding and firewall
  implications. Published ports can bypass expected ufw filtering; do not assume
  existing firewall rules alone protect them. See [Docker's networking guidance](https://docs.docker.com/engine/network/packet-filtering-firewalls/).
- Use generic placeholders in notes: LAB_HOST, LAB_USER, PATH_TO_PRIVATE_KEY and
  IMAGE_REFERENCE. Do not commit real inventory, credentials, raw diagnostic dumps
  or identifying infrastructure values.
- Remove only named lab resources after review; no broad prune/remove operations.
- Installation, runtime experiments and recovery actions require operator approval.

## KAN-19 acceptance criteria

Documentation review can be accepted independently; it does not complete runtime work.

- [ ] Goals, architecture, boundaries and later-ticket scope reviewed.
- [ ] Image/container/VM and run/start/stop/remove distinctions explained in the
      operator's own words; reading is not evidence of mastery.
- [ ] Host selection and sanitized resource/network/workload assessment recorded.
- [ ] Installation/access/image choices explicitly approved before execution.
- [ ] If installation is needed, it is performed only under approved scope and its
      result recorded. Existing installation must be inspected, not assumed usable.
- [ ] One reviewed compatible container is operated; logs, state and exit status
      observations are recorded. Short-lived containers need not remain running.
- [ ] Stop/start and removal behavior explained with actual evidence where applicable.
- [ ] Named lab container cleaned up; retained image/resources explicitly documented.
- [ ] Existing lab remains healthy without unintended service/port changes.
- [ ] Results and limitations reviewed through the normal Git/Jira workflow.

Use `feature/KAN-19-docker-fundamentals`, `KAN-19: Description` commits and a
`KAN-19: Description` PR title when separately authorized. This documentation task
does not stage, commit, push, merge or create a PR.

## Completion assessment and next evidence

Use the [acceptance evidence matrix](kan19-evidence.md) as the current review record.
It maps every original criterion above to verified, operator-reported, partial or
not-completed status without repeating raw diagnostic dumps. No additional lifecycle
runs are required just to regenerate evidence already captured.

Exercises 2–4 have current stored-state/log verification; Exercise 3/4 execution and
immediate CLI outcomes were captured by prior Codex sessions. The original removed
test remains operator-reported. Engine version, ARM64 context and bounded resource/port observations
have been checked. Conversational learning review is now documented with needed
clarifications, not labeled independent mastery. Full resource/network baseline
and original access-decision records remain limited. Removal/persistence understanding
and December 24 Ubuntu health verification are complete with operator-reported
evidence, including clarification where needed. Final PR/operator review remains
pending; no independent learner execution or current Codex Ubuntu health success
is claimed.

Ready for final review, not ticket closure. PR #1's planning-only description should
be updated only after approved Git publication. Keep four exercise containers and
both images retained; cleanup needs separate explicit approval. Continue learning
with [exercises](exercises.md), [session checklist](session-checklist.md) and separate
[solutions](exercise-solutions.md). Later networking/volumes/builds/Compose are not
additional KAN-19 completion requirements.
