# KAN-22 — Docker bridge networking

Phase 1 inspected Docker networking and prepared `kan22-bridge`. Phase 2 tested
container-name DNS, HTTP communication, and client-local localhost using two
temporary containers; both were removed afterward.
See [recorded validation](VALIDATION.md) for observations and limitations.

## What a bridge network does

A Docker bridge connects containers on one Docker daemon host. Containers on the
same network can communicate with each other; separate bridge networks provide
network separation by default. This is not a complete security boundary: published
ports, routing rules, and containers attached to multiple networks can provide
other paths.

With Docker Desktop on the Mac, the bridge lives inside Docker's Linux VM. That
VM is separate from the existing Ubuntu/UTM infrastructure lab.

| Aspect | Default `bridge` | User-defined `kan22-bridge` |
| --- | --- | --- |
| Creation | Docker supplies it | Created explicitly for KAN-22 |
| Selection | Used by ordinary `docker run` when no network is specified | Select explicitly with `--network kan22-bridge` |
| Container-name lookup | No automatic peer-name DNS; legacy links are not used here | Docker provides automatic DNS for names and network aliases |
| Membership | Can mix otherwise unrelated containers | Deliberate membership groups the lab's containers |
| Configuration | Shared daemon-managed default bridge | Separately configurable network |

## Container names and localhost

On a user-defined bridge, a client can address a peer by its container name or
network alias rather than hardcoding its changing IP address. Both containers
must be attached to that network, and the target process must listen on a
reachable interface and port. DNS resolution alone does not prove HTTP health.

`localhost` (including `127.0.0.1`) refers to the requesting container's own
network namespace in these ordinary bridge-network exercises. It does not refer
to a peer container, the Mac, or the UTM VM. A server bound only to container
loopback cannot accept connections from another container. The separate KAN-20
Python application listens on `0.0.0.0:8000`, which permits container-network
access when it is later run with an appropriate network.

## Container ports versus published host ports

Containers sharing a bridge use the destination's **container port**, for example
`http://<server-container-name>:8000/health`. They do not need a published host
port to communicate. Processes on the same bridge may reach each other's
listening ports; a bridge does not provide per-port application access control.

Publishing with `-p` creates a host-to-container forwarding path for clients
outside that network. For a later local-only test, binding the published port to
host loopback limits exposure compared with binding all host interfaces. First
check for host-port conflicts; do not stop another workload to free a port.
`EXPOSE` in a Dockerfile documents a port but does not publish it.

## Phase 1 outcome and safety

`kan22-bridge` was created with the `bridge` driver, local scope, and label
`lab=KAN-22`. Inspection showed no attached containers. `Internal=false`: this is
a separate user-defined network, **not an internet-disconnected network**.
Docker allocated its subnet automatically; future tests should use names rather
than copy environment-specific addresses.

The default bridge ID changed during Docker Desktop startup. The
[validation record](VALIDATION.md#default-bridge-identity-investigation) separates
the startup evidence from the inferred explanation. No application-health test
was performed during Phase 1. Phase 2 subsequently verified the temporary
API endpoint and same-network communication, not unrelated application health.

## Phase 2 results and remaining exercises

Completed: a temporary client resolved `kan22-health-api`, received HTTP 200 and
`{"status": "healthy"}` from `/health`, and could not connect to its own
`localhost:8000`. Neither container published a host port. Both were removed and
the network retained. The API stopped with exit code 0; the sleep client stopped
with code 137 after the timeout, so its shutdown was not graceful. See the
[Phase 2 evidence](VALIDATION.md#phase-2--container-communication-tests).

The sequence below describes the learning progression. Steps 1–4 and cleanup
were performed in Phase 2; cross-network and host-publication exercises remain
untested and require separate approval.

1. Check the context, existing resource names, suitable local images, and current
   network membership. Preserve all unrelated workloads and retained lab data.
2. Run a temporary server and bounded client on `kan22-bridge`, using unique KAN-22 names.
3. Investigate peer-name resolution, then request the server's container port
   without publishing a host port. Record DNS and HTTP evidence separately.
4. Compare a peer-name request with a request to the client's `localhost` to
   explain why they reach different destinations.
5. With explicit approval, compare membership on separate networks without
   reconnecting or modifying unrelated containers. Record expected failures as
   well as successes; do not treat one failed request as proof of isolation.
6. If needed, separately demonstrate host-loopback port publication after checking
   availability. Record container names, commands, exit codes, and observations.
7. Agree on cleanup for only newly created Phase 2 resources. Leave the Phase 1
   network available until its removal is approved.

## Official references

- [Bridge network driver](https://docs.docker.com/engine/network/drivers/bridge/)
- [Container networking and DNS](https://docs.docker.com/engine/network/)
- [Port publishing](https://docs.docker.com/engine/network/port-publishing/)
- [Network inspection](https://docs.docker.com/reference/cli/docker/network/inspect/)
