# KAN-20 — Minimal Python Health Application

An isolated Docker learning app using Python's standard-library HTTPServer.
No external Python dependencies, Flask, systemd or Ansible changes are required.
GET /health returns HTTP 200 and JSON {"status": "healthy"}; other GET paths
return 404. The server binds 0.0.0.0:8000 inside the container and handles SIGTERM
for a clean Docker stop. This endpoint reports that the process can serve a request,
not dependency health or production readiness.

## Build

From the docker-lab repository root, with the intended Docker context selected:

```bash
docker build -t kan20-health:v1 kan20-health
```

The base is python:3.12-slim; Docker may download it during the first build.
The build context is only this directory; .dockerignore allows only build inputs.
The application runs as numeric non-root user/group 10001:10001. The base tag is
mutable, so this is not a digest-pinned reproducible-build claim.

## Run and test

First confirm host port 8000 is free and the test name is unused. If occupied,
stop and report rather than stopping another service or overwriting a container.
With Docker Desktop, host means the Mac-side published endpoint; an existing
separate UTM VM has its own loopback and is not the target of these commands.

```bash
docker run --pull=never -d --name kan20-health-test -p 127.0.0.1:8000:8000 kan20-health:v1
curl --fail --max-time 5 -i http://127.0.0.1:8000/health
docker logs --tail 20 kan20-health-test
```

Expect HTTP 200, Content-Type application/json and {"status": "healthy"}.
Host publication is deliberately loopback-only; do not change it to all interfaces
without reviewing exposure. EXPOSE documents the container port; -p publishes it.

## Stop and remove only this test container

After inspecting the response and logs:

```bash
docker stop --timeout 10 kan20-health-test
docker inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.State.Error}}' kan20-health-test
docker rm kan20-health-test
```

A normal graceful stop should show exited, exit code 0 and an empty stored error.
Removal deletes this container; the image remains for learning. Do not prune or
remove existing KAN-19 containers, images, networks, volumes or unrelated workloads.

## Limitations

This is a small single-process HTTP lab, without TLS, authentication, dependency
checks or production HTTP-server hardening. No restart policy, ports other than
8000, host mounts or privileged mode are required. Changes here do not migrate or
replace the existing Ansible-managed application.
