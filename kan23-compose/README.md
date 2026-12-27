# KAN-23 — Two-service Docker Compose health lab

**Controlled runtime validation passed on December 27, 2026.**
The API was built, the client image pulled, and both services tested. Project
containers and its default network were removed afterward; images were retained.
See [validation checklist and evidence](VALIDATION.md) before execution.

## Design

Compose declares services and their dependencies in [compose.yaml](compose.yaml).
It turns repeated container CLI choices into a reviewable configuration.

- `api` builds the unchanged [KAN-20 Dockerfile](../kan20-health/Dockerfile) and
  [Python application](../kan20-health/app.py), using the dedicated tag
  `kan23-health-api:local`. This avoids reliance on an unpublished local KAN-20
  image and avoids overwriting that image. The build context is source-controlled
  and restricted by KAN-20's `.dockerignore`. Python listens on `0.0.0.0:8000`,
  runs as `10001:10001`, and returns HTTP 200 with `{"status": "healthy"}` at
  `/health`. No source is copied or modified for this lab.
- `client` uses the small, version-pinned `curlimages/curl:8.18.0` image. Its
  registry manifest includes Linux ARM64. The image's curl entrypoint receives
  the configured flags: connection timeout 3 seconds, total timeout 10 seconds,
  failure on HTTP errors, response headers, and no proxy for the internal request.
- The project name is `kan23-health-lab`. Compose creates its own default network
  `kan23-health-lab_default`; neither service joins `kan22-bridge` or any external
  network. No host ports, mounts, volumes, fixed IPs, or container names are set.
  The network is not marked internal: it does not promise blocked internet egress.

The client resolves service name `api` through Docker DNS and calls
`http://api:8000/health` on the **container port**, without host port publication.
Its `localhost` would refer to itself, as demonstrated in KAN-22.

## Running is different from healthy

A running process may not yet accept requests. The API health check uses Python's
standard-library `http.client` and `json`, already supplied by the image; curl or
wget is not assumed to exist in the API. It checks local HTTP 200 and the expected
JSON, with a two-second socket timeout and three-second healthcheck timeout.

`depends_on: condition: service_healthy` gates client startup on API health.
This is an initial readiness dependency, not continuous supervision: later API
failure does not automatically rerun the client or restart services. The client
is one-shot: success means it exits 0 after printing the response. The API keeps
running. An exited successful client is expected, not a service failure. Curl
fails on transport/HTTP errors but does not itself validate the JSON body;
compare its output with the expected body during acceptance.

## Prerequisites and reproducibility limits

Use the repository checkout, Docker Engine in `desktop-linux`, and Compose
supporting long-form health dependencies and top-level project names. Preparation
used Compose `v5.8.1`. Before runtime, check for existing project, container,
or generated network collisions; these remain blocking until investigated.
A retained `kan23-health-api:local` image from a previous successful KAN-23 session
is expected and permitted after verifying its ownership and provenance against
the recorded build evidence. An unexpected or unverified image using that tag is
a conflict: stop and investigate. A repeat session must not require deleting the
intentionally retained image. These checks are point-in-time observations, not
reservations.

The KAN-20 base `python:3.12-slim` and version-tagged client are mutable registry
references. This is repeatable source/configuration, not a bit-for-bit pinned
build or a vulnerability assessment. A later build/pull needs network access,
space, and explicit approval. No software installation is required now.

## Commands for an approved repeat session

Run from the repository root. These are repeat-session instructions; the exact validated sequence and
observations are recorded in VALIDATION.md. Keep the explicit project/file options to avoid targeting
another Compose project; do not override them with a different name.

```bash
dc() { docker --context desktop-linux compose -p kan23-health-lab -f kan23-compose/compose.yaml "$@"; }
# Read-only preflight and configuration checks:
docker --context desktop-linux compose ls --all
docker --context desktop-linux network ls
docker --context desktop-linux image ls kan23-health-api
dc config --quiet
dc config --services
```

Only after approval to build, pull, and create project resources:

```bash
dc up --build -d
# Read-only inspection; expect api running/healthy and client exited 0:
dc ps --all
dc logs --no-color api client
API_ID=$(dc ps --all --quiet api)
CLIENT_ID=$(dc ps --all --quiet client)
docker --context desktop-linux inspect "$API_ID" --format '{{.State.Status}} {{.State.Health.Status}} {{json .NetworkSettings.Ports}}'
docker --context desktop-linux inspect "$CLIENT_ID" --format '{{.State.Status}} {{.State.ExitCode}} {{json .State.Error}}'
# Read-only DNS probe from the API, using its existing Python runtime:
dc exec -T api python -c 'import socket; print("api resolves:", bool(socket.getaddrinfo("api", 8000)))'
docker --context desktop-linux network inspect kan23-health-lab_default --format '{{range .Containers}}{{.Name}} {{end}}'
```

Detached `up` returning successfully is not acceptance evidence. Collect client
logs (HTTP 200 and healthy JSON), exit code, API health, and membership. The
combined Compose log view omitted the client body without a trailing newline
during validation; use direct container logs if needed:

```bash
docker --context desktop-linux logs "$CLIENT_ID"
```

A stopped one-shot client may not appear among active network endpoints. DNS resolution
from the API supplements the client's successful service-name request; it does
not replace that client evidence. If startup fails, inspect first and stop for
review rather than automatically rerunning, downloading alternatives, or cleaning.

After evidence collection and approval for project cleanup:

```bash
dc down --timeout 10
# Read-only confirmation:
dc ps --all
docker --context desktop-linux network ls --filter label=com.docker.compose.project=kan23-health-lab
```

`down` removes this project's containers and default network. It retains images;
no image removal, `--volumes`, `--remove-orphans`, or prune is needed. Inspect
ownership before cleanup and stop if unexpected project members appear. Compare
unrelated inventories before/after; do not start, stop, or reconnect their
resources. Preserve `.DS_Store`, KAN-19/20/21/22 resources, and the UTM VM.

## References

- [Compose startup order and readiness](https://docs.docker.com/compose/how-tos/startup-order/)
- [Compose networking](https://docs.docker.com/compose/how-tos/networking/)
- [Compose config](https://docs.docker.com/reference/cli/docker/compose/config/)
