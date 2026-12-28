# KAN-25 — Dockerfile optimization and image security

**Controlled build/cache and default-port runtime validation completed.**
Both variants returned equivalent healthy/404 JSON responses, ran non-root, and
stopped with exit 0. Test containers and temporary contexts were removed; four
comparison image tags remain. See [actual results and limitations](VALIDATION.md).
This directory is independent of earlier labs; no vulnerability scan was run.

## Shared application and dependencies

Both Dockerfiles run the same [Flask application](app.py): GET `/health` returns
HTTP 200 and `{"status":"healthy"}`; unknown routes return JSON 404. `APP_PORT`
selects the port (default 8000, validated integer range 1–65535). Binding is
`0.0.0.0` inside the container; EXPOSE documents default port 8000 and does not
publish a host port or change when APP_PORT changes. Do not publish ports during
the planned tests; use in-container standard-library clients.

`requirements.txt` pins Flask `3.1.3`, whose published metadata supports Python
3.9+ and therefore the selected Python 3.12 family. Flask brings Werkzeug and
other dependencies; this is a fixed **direct** dependency, not a full transitive
lock. Pip resolves transitive versions during each uncached installation. Both
builds use the same manifest and target layout `/opt/python`; `PYTHONPATH` makes
these dependencies importable without copying the builder's whole filesystem.
`--only-binary=:all:` requires compatible wheels rather than installing a compiler;
missing wheels are a build failure, not permission to add tools silently.

Werkzeug's `make_server` provides a single-process educational WSGI server. Debug
mode and auto-reload are off. SIGTERM exits 0 and closes the socket in `finally`;
requests interrupted by shutdown need not finish. This is not a production server,
load test, authentication system, or dependency-health monitor. The endpoint
reports only that this application can respond.

## What the Dockerfiles compare

| Aspect | Baseline | Optimized |
| --- | --- | --- |
| Structure | Single stage | Builder plus runtime stage |
| Base | `python:3.12.16-slim-bookworm` | Same version/family in both stages |
| Copy ordering | Application and manifest before pip | Manifest before pip; app only in final stage |
| Dependency install | Pip cache retained in resulting image | No pip download cache; copy installed dependencies only |
| Runtime identity | UID/GID 10001 | UID/GID 10001 |
| Entrypoint behavior | `python app.py` | Identical |

Docker caches layers based on instructions and their inputs. In the baseline,
an application edit changes the COPY layer before pip and should invalidate the
subsequent install. In the optimized file, the builder's dependency inputs remain
unchanged, so its install should remain cached; only final application COPY and
subsequent metadata may change. Confirm actual BuildKit output rather than
assuming every rebuild is cached.

Multi-stage boundaries keep intermediate build files out of the runtime image.
For pure-Python dependencies without compilers this can yield modest savings:
both images still contain the Python slim base, its bundled tools (including pip),
and Flask's dependencies. The baseline's retained pip cache is one deliberate
source of extra size. No claim is made that multi-stage alone is smaller or
faster. Initial builds can take longer; an app-only rebuild is the primary
cache-reuse experiment. Registry/network speed, existing caches, platform,
attestations, and shared layers all affect timings and size measurements.

Both variants run non-root, so comparisons do not conflate cache improvements
with changing runtime identity. The application/dependency files are root-owned
and readable by the runtime user. Non-root reduces privileges; it does not replace
capability restrictions, patching, scanning, authentication, or workload isolation.
Neither Dockerfile installs OS build tools or embeds secrets.

## Approved repeat-session experiments

Commands below are **repeat-session instructions requiring runtime approval**.
The exact completed session and measurements are recorded in VALIDATION.md. Run from the
repository root using context `desktop-linux`. Stop if the proposed tags or
container names already exist with unknown ownership. Capture existing resource
IDs/states first; preserve prior lab resources and data.

### Build and inspect

```bash
docker --context desktop-linux image ls kan25-flask
docker --context desktop-linux ps -a --filter name=kan25-
# After approval to build (base/dependency downloads may be required):
docker --context desktop-linux build --progress=plain -f kan25-dockerfile-optimization/Dockerfile.baseline -t kan25-flask:baseline kan25-dockerfile-optimization
docker --context desktop-linux build --progress=plain -f kan25-dockerfile-optimization/Dockerfile.optimized -t kan25-flask:optimized kan25-dockerfile-optimization
# Read-only comparisons:
docker --context desktop-linux image inspect kan25-flask:baseline kan25-flask:optimized --format 'Tags={{json .RepoTags}} ID={{.Id}} Size={{.Size}} User={{.Config.User}} Cmd={{json .Config.Cmd}}'
docker --context desktop-linux history --no-trunc kan25-flask:baseline
docker --context desktop-linux history --no-trunc kan25-flask:optimized
```

Use outer time limits for builds and record elapsed time, base/platform/image IDs,
resolved dependency versions, context size, and pip/COPY cache hits. Image `Size`
is not registry compressed size or the incremental disk usage when layers are
shared. History shows the final image, not every discarded builder layer; retain
build logs to inspect builder activity. No cache pruning is needed or approved.

### Cache experiment

After initial builds and an unchanged rebuild control, copy only the approved
build inputs into a temporary experiment context **outside the repository**.
Record checksums, make a harmless application-only comment change there, and
rebuild both variants with separate experiment tags. Keep requirements and bases
unchanged. Compare pip-step cache hits and elapsed times. Do not edit earlier
labs or modify the canonical source just to provoke cache invalidation.

Check resolved dependency versions between images. Mutable base tags and unlocked
transitive dependencies can change during baseline's reinstallation while the
optimized install stays cached; if they differ, the result is not a clean timing
or runtime comparison. Record the confounder rather than claiming equivalence or
silently changing the manifest. A later hash-locked dependency set and base digest
could improve experimental control but are outside this initial lab.

### Runtime equivalence

After approval, start each variant sequentially under a unique lab container
name. These commands are a template for the baseline; repeat using
`kan25-flask-optimized` and `kan25-flask:optimized` only after checking name safety.
No restart policy, mount, host port, or new network is needed:

```bash
docker --context desktop-linux run --pull=never -d --name kan25-flask-baseline --label lab=KAN-25 --network none --cap-drop ALL --security-opt no-new-privileges=true kan25-flask:baseline
# Bound readiness checks to 30 seconds; example requests have 3-second socket timeouts.
docker --context desktop-linux exec kan25-flask-baseline python -c 'import http.client; c=http.client.HTTPConnection("127.0.0.1",8000,timeout=3); c.request("GET","/health"); r=c.getresponse(); print(r.status,r.read().decode()); c.close()'
docker --context desktop-linux exec kan25-flask-baseline python -c 'import http.client; c=http.client.HTTPConnection("127.0.0.1",8000,timeout=3); c.request("GET","/missing"); r=c.getresponse(); print(r.status,r.read().decode()); c.close()'
docker --context desktop-linux exec kan25-flask-baseline python -c 'import os,importlib.metadata; print("uid/gid:",os.getuid(),os.getgid()); print("Flask:",importlib.metadata.version("Flask"))'
docker --context desktop-linux inspect kan25-flask-baseline --format '{{.Config.User}} {{.HostConfig.Privileged}} {{json .HostConfig.CapDrop}} {{json .HostConfig.PortBindings}} {{json .Mounts}}'
docker --context desktop-linux logs --tail 20 kan25-flask-baseline
```

Compare parsed JSON/statuses, not whitespace or the HTTP Date header. Expect
health 200, missing route 404, UID/GID 10001, no privileges/ports/mounts. The example
commands print evidence; they are not assertion-based acceptance tests. No Docker
HEALTHCHECK is configured: a running container does not itself imply readiness.
Separately test `APP_PORT=8080` with an approved fresh name and `-e APP_PORT=8080`,
requesting port 8080 internally; do not reuse a running container to change config.

### Scoped cleanup

After evidence collection and approval, gracefully stop only the verified lab
container, record exit state, and remove it:

```bash
docker --context desktop-linux stop --timeout 10 kan25-flask-baseline
docker --context desktop-linux inspect kan25-flask-baseline --format '{{.State.Status}} {{.State.ExitCode}} {{json .State.Error}}'
docker --context desktop-linux rm kan25-flask-baseline
```

Repeat only for test containers created during the approved session. Preserve
images for review; no image removal, named-volume/network removal, `prune`, or
broad cleanup is part of this lab. Temporary experiment contexts and tags should
be inventoried; any later deletion requires explicit approval and must be scoped.
Compare unrelated resource metadata before/after. Leave `.DS_Store` untouched.

## Limitations and references

The controlled session observed the expected cache behavior and equivalent
default-port HTTP/shutdown behavior. Logical image sizes were 220,670,009 bytes
(baseline) and 218,330,494 bytes (optimized), a 2,339,515-byte reduction (~1.06%).
Single app-change build samples were 2.189s versus 0.355s; unchanged samples were
0.390s versus 0.630s. These are observations from one ordered run, not general
performance or security guarantees. Both images had no gcc/g++/make on PATH,
retained pip, and ran with zero effective capabilities in the test configuration.
APP_PORT override/error cases and vulnerability scanning remain untested. Version-specific base tags remain mutable; direct pinning
alone is not a reproducible lock or vulnerability assessment. Both images may
contain the same dependency vulnerabilities; reduced size is not proof of safety.
Werkzeug development serving, no TLS/authentication, single-process operation,
and interrupted-request behavior are learning-lab limitations. Linux ARM64 builds and resolved package compatibility passed for this session;
other platforms and future resolutions remain untested.

- [Flask installation and supported Python versions](https://flask.palletsprojects.com/en/stable/installation/)
- [Flask 3.1.3 package metadata](https://pypi.org/project/Flask/3.1.3/)
- [Docker cache optimization](https://docs.docker.com/build/cache/optimize/)
- [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/)
