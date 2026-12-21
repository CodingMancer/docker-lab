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
No Docker Desktop or Engine installation is assumed here.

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
screen. All runtime demonstrations and installation remain unperformed by this work.
Compose, custom images, Nginx integration, volumes and CI/CD are later milestones.
