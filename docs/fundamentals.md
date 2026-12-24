# Docker Fundamentals — KAN-19

Read the [ticket plan](project-plan.md) before any execution. This document explains
planned commands; none were run while preparing it. It is not an installation guide.

## Images versus containers

An image is the packaged filesystem and startup configuration used to create a
container. A container is an instance with its own lifecycle and writable layer.
Several containers can start from one image without becoming the same instance.
Removing a container does not remove the image; stopping it does not remove its
writable layer. Deliberate persistent data needs a separate storage design, explored
later. Do not mount existing application data for this first exercise.

In our lab, KAN-19 uses a reviewed existing image to learn lifecycle behavior.
Building an image for the Ansible project's Python API is a later ticket, not a
prerequisite for understanding containers. See [Docker's container introduction](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/).

## Containers versus virtual machines

A VM has its own guest kernel on virtualized hardware. A Linux container isolates
processes while sharing the Docker host's Linux kernel. Containers are not miniature
VMs with a required systemd boot sequence, nor a promise of complete security isolation.
On an Ubuntu Docker host, the existing systemd services remain host processes outside
the exercise. The Docker daemon itself also consumes resources.

A Docker CLI on a Mac can talk to a Linux daemon elsewhere. The selected context
identifies that endpoint; where the CLI runs is not necessarily where workloads run.
Choosing the host and checking context prevents accidentally experimenting elsewhere.
Read-only review now verifies desktop-linux with a Linux ARM64 daemon and the
retained lab images/containers. See [evidence](kan19-evidence.md) for scope and gaps;
no Ubuntu daemon is inferred and no second runtime is needed to match an older plan.

## Lifecycle commands: examples for later approved execution

Use a reviewed image reference and a unique disposable name. All uppercase tokens
are placeholders. Do not execute this table as a script. The image's default command
determines whether it stays running or exits immediately; neither outcome alone
establishes a fault. A long-running demonstration command must be chosen and reviewed
with the image. The run example intentionally has no ports, volumes or privileges.

| Command | Meaning and intended observation | Effect |
|---|---|---|
| `docker context show` | Identify selected context; inspect its endpoint before use | Queries local configuration |
| `docker context inspect CONTEXT_NAME` | Confirm intended daemon endpoint; keep identifying output private | Query |
| `docker version` | Distinguish client from server information; server errors may indicate access/daemon issues | Query; contacts configured daemon |
| `docker image ls` | List local images; their presence does not mean containers are running | Query |
| `docker pull IMAGE_REFERENCE` | Download the approved image; confirm native architecture and source | Changes image storage; network access |
| `docker run --name CONTAINER_NAME -d IMAGE_REFERENCE` | Create and start a new container; record its ID and actual state | Changes daemon/container state; can pull if missing |
| `docker ps -a` | Include stopped containers rather than assuming an empty running list means none exist | Query |
| `docker inspect CONTAINER_NAME` | Inspect state, configuration and exit code; protect raw output | Query |
| `docker logs CONTAINER_NAME` | Inspect captured stdout/stderr; empty logs may be legitimate | Query |
| `docker stop CONTAINER_NAME` | Request stop of the named running container; verify state afterward | Changes runtime state |
| `docker start CONTAINER_NAME` | Start the same stopped instance with its configured command | Changes runtime state |
| `docker rm CONTAINER_NAME` | Remove only the named stopped container and its writable layer | Destructive to that disposable instance |

`run` creates an instance; `start` reuses one. Review exit codes and logs before
changing anything. Do not use forced removal or broad prune commands to simplify
cleanup. See [Docker run reference](https://docs.docker.com/reference/cli/docker/container/run/).
These examples are not resource-limit approval; capacity and limits must be agreed
before executing them on a limited/shared VM.

## Host versus container networking

Host and container normally have separate network namespaces. Container loopback
refers to that container; host loopback refers to the Docker host. A host socket and
a container socket may use the same port number without conflict. Publishing maps
a host address/port to a container port; two workloads cannot claim the same host
address/port combination in the usual configuration.

For a future Python milestone, host `127.0.0.1:18000` could map to container port
8000 if available. It would not replace the existing host app on loopback port 8000.
The copied Python app would need to listen on container `0.0.0.0:8000` for normal
bridge publication; preserve the existing Ansible app unchanged. `EXPOSE` documents
a port; it does not itself publish one. No HTTP publishing is needed in KAN-19.

Publishing without a host address is broader than deliberate loopback binding.
A request to 127.0.0.1 on the Mac does not reach Ubuntu's loopback. Review these
boundaries before later proxy testing. [Port publication reference](https://docs.docker.com/engine/network/port-publishing/)

## What KAN-19 intends to demonstrate

1. Explain the image, container, host and VM boundaries using the chosen environment.
2. Record resource/architecture/network baseline without disclosing private values.
3. After approval, operate one disposable native-compatible container and compare
   expected state with observed logs, inspection and exit status.
4. Explain why a container stopped, why start differs from run, and what removal loses.
5. Clean up only the named exercise resource and verify the existing lab is unaffected.

Success requires recorded observations, not just copied commands or an empty error
screen. The operator reports the first hello-world lifecycle completed; this
documentation update did not perform runtime demonstrations or installation.
Compose, custom images, Nginx integration, volumes and CI/CD are later milestones.

## Interpreting the hello-world work already reported

hello-world is a short-lived program: successful execution ends, so its container
can legitimately be Exited rather than Up. The operator inspected logs and exit
status before original removal; that instance's exact historical result remains
operator-reported. The image is now verified retained. Exercise 2's separate retained
instance is verified exited/0 with greeting logs. No rerun is required
just to replace an observation already made.

## Lifecycle, state and exit status

Think **image → created instance → running main process → exited instance → removed**.
`docker ps` shows running containers by default; `docker ps -a` also shows stopped
ones. `docker start` reuses a stopped instance; `docker run` creates another. Detached
mode releases the terminal but does not keep a completed main process alive.
See [running containers](https://docs.docker.com/engine/containers/run/).

A completed main process records an exit code: zero conventionally means success;
nonzero needs interpretation using the command and logs. Docker run can also fail
before an application starts (for example CLI/daemon/image/command errors). Inspect
State.Status, State.ExitCode, State.Error and timestamps together. An exited state
alone is not an incident, and a process exit code is not a full health assessment.

## Logs versus inspection

Logs answer "what did the process emit?" Inspect answers "what object/configuration/
state does Docker record?" Both apply to retained stopped containers; removal loses
that convenient container evidence. A running process may emit nothing; application
file logs or logging-driver configuration can limit what docker logs shows. Protect
inspection output: environment settings, mounts and network data can be sensitive.
References: [logs](https://docs.docker.com/engine/logging/) and
[container inspection](https://docs.docker.com/reference/cli/docker/container/inspect/).

For later approved diagnostics, select a single known lab container rather than
all resources. Read-only query templates (not executed here):

```bash
docker container inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.State.Error}}' CONTAINER_NAME
docker logs --tail 30 CONTAINER_NAME
```

## Safe cleanup and troubleshooting method

1. State expected behavior before running anything: should the main process finish
   or stay alive? Which daemon/context and exact resource name are intended?
2. Compare current state and timestamps with that expectation. Distinguish client
   errors, creation failures, process exits and request failures.
3. Collect minimal relevant logs/inspection before considering a change. Avoid
   copying raw output or private environment values into Git.
4. Propose one hypothesis and the least-disruptive observation that could reject it.
   Record expected versus actual results; do not restart everything as a first step.
5. Change only an approved disposable resource, then verify the hypothesis and scope.
6. Cleanup is a separate decision: verify name/ownership and stopped state, obtain
   explicit removal approval, and remove only that resource. Preserve images,
   volumes, networks and unrelated workloads unless separately authorized.

**Protected resources:** all unrelated containers, images, volumes and networks
are outside every exercise. Do not inspect their contents, stop, rename or remove
them. No wildcard cleanup, prune, forced deletion or daemon/system changes.
[Docker removal reference](https://docs.docker.com/reference/cli/docker/container/rm/)

Continue with the [exercises](exercises.md); consult the separate solution notes
only after making a prediction and recording an attempt. Completion requires your
observations and explanation, not commands executed by an assistant.
