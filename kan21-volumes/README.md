# KAN-21 — Docker volumes and persistent data

An isolated Alpine-only learning lab. No Dockerfile, application dependencies,
network access, ports, host sockets, or UTM changes are needed.

## Three storage choices

- **Container writable layer:** changes belong to one container. Stopping and
  restarting that container retains them; removing it discards them. A fresh
  container from the same image does not inherit those files.
- **Named volume:** Docker manages storage independently of a container. Reattach
  the same volume to recover its files after removing the original container.
- **Bind mount:** an explicitly chosen host directory appears at a container path.
  Host and container see the same files. A writable mount can change host data;
  use only this lab's directory, and use `readonly` for readers.

Both mount types outlive container removal. Persistence is not a backup. A mount
can hide existing files at its destination; this lab uses an otherwise empty
`/data`. The Docker Desktop volume mountpoint lives in Docker's Linux environment,
not the separate UTM VM or a directly browsable Mac directory. Bind mounts use the
Mac directory shared with Docker Desktop. Remote Docker contexts resolve bind
sources on the daemon host, so these instructions require `desktop-linux`.

## Already validated resources

- Named volume: `kan21-volumes-data`, labeled `lab=KAN-21`.
- Volume file: `/data/persistent.txt` contains `KAN-21: named volume persists`.
- Bind directory: `kan21-volumes/bind-data/`.
- `from-host.txt`: `KAN-21: host updated after container removal`.
- `from-container.txt`: `KAN-21: created in the container`.
- No lab test containers remain. Data is deliberately retained for hands-on review.
- Pre-existing `kan21-data` and `kan21-test` are separate resources: do not reuse,
  stop, remove, or alter them.

[VALIDATION.md](VALIDATION.md) contains every Docker command executed and its
observed output, including mount metadata before container removal.

## Fresh, reproducible walkthrough

Run the blocks in order from the repository root. Use a local Docker Desktop
context. First inspect without altering existing resources:

```bash
docker context show
docker ps -a --format '{{.Names}}'
docker volume ls --format '{{.Name}}'
```

Use the official Alpine image already available during validation, pinned by its
repository digest. This avoids changing an existing image tag. If the digest is
not local, an explicit `docker pull "$KAN21_IMAGE"` is needed before proceeding;
it downloads the image rather than changing containers. The pinned historical
image is a controlled, network-disabled demonstration, not a production security
recommendation. Do not use mutable `latest` to claim identical reruns.

Set a fresh volume, prefix and bind directory for each new walkthrough. These
`-review` names are separate from the completed validation resources. If any
name/directory is occupied, stop and choose unused names; do not overwrite data.
The checks below intentionally refuse reuse. Do not continue after a failed check.

```bash
KAN21_IMAGE='alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab'
KAN21_VOLUME='kan21-volumes-review-data'
KAN21_PREFIX='kan21-volumes-review'
KAN21_BIND="$PWD/kan21-volumes/bind-data-review"

test "$(docker context show)" = desktop-linux || exit 1
docker image inspect "$KAN21_IMAGE" >/dev/null || exit 1
if docker volume inspect "$KAN21_VOLUME" >/dev/null 2>&1; then
  echo 'Volume already exists; choose a fresh lab name.'; exit 1
fi
for suffix in layer-writer layer-reader volume-writer volume-reader bind-writer bind-reader; do
  if docker container inspect "$KAN21_PREFIX-$suffix" >/dev/null 2>&1; then
    echo 'Container name already exists; choose a fresh prefix.'; exit 1
  fi
done
test ! -e "$KAN21_BIND" || exit 1
mkdir "$KAN21_BIND" || exit 1
printf '%s\n' 'KAN-21: created on the host' > "$KAN21_BIND/from-host.txt"
```

### 1. Container writable layer

```bash
docker create --name "$KAN21_PREFIX-layer-writer" --network none "$KAN21_IMAGE" sh -c 'printf "%s\n" "KAN-21: writable layer only" > /tmp/kan21-layer.txt; cat /tmp/kan21-layer.txt'
docker start -a "$KAN21_PREFIX-layer-writer"
docker inspect --format '{{json .Mounts}}' "$KAN21_PREFIX-layer-writer"
docker rm "$KAN21_PREFIX-layer-writer"
docker run --rm --name "$KAN21_PREFIX-layer-reader" --network none "$KAN21_IMAGE" sh -c 'test ! -e /tmp/kan21-layer.txt && echo "Layer file absent in new container"'
```

Expect no mounts (`[]`) and `Layer file absent in new container`.

### 2. Named volume persistence

```bash
docker volume create --label lab=KAN-21 --label purpose=persistence-demo "$KAN21_VOLUME"
docker volume inspect "$KAN21_VOLUME"
docker create --name "$KAN21_PREFIX-volume-writer" --network none --mount "type=volume,source=$KAN21_VOLUME,target=/data" "$KAN21_IMAGE" sh -c 'printf "%s\n" "KAN-21: named volume persists" > /data/persistent.txt; cat /data/persistent.txt'
docker start -a "$KAN21_PREFIX-volume-writer"
docker inspect --format '{{.State.ExitCode}} {{json .Mounts}}' "$KAN21_PREFIX-volume-writer"
docker rm "$KAN21_PREFIX-volume-writer"
docker create --name "$KAN21_PREFIX-volume-reader" --network none --mount "type=volume,source=$KAN21_VOLUME,target=/data,readonly" "$KAN21_IMAGE" cat /data/persistent.txt
docker start -a "$KAN21_PREFIX-volume-reader"
docker inspect --format '{{.State.ExitCode}} {{json .Mounts}}' "$KAN21_PREFIX-volume-reader"
docker rm "$KAN21_PREFIX-volume-reader"
```

Both containers print the same marker. Inspect shows `Type: volume`, the chosen
volume name and destination `/data`; writer `RW` is true, reader `RW` is false.
Exit codes should be 0. The volume still exists after both containers are removed.

### 3. Bind mount and host edits

```bash
docker create --name "$KAN21_PREFIX-bind-writer" --network none --mount "type=bind,source=$KAN21_BIND,target=/data" "$KAN21_IMAGE" sh -c 'cat /data/from-host.txt; printf "%s\n" "KAN-21: created in the container" > /data/from-container.txt'
docker start -a "$KAN21_PREFIX-bind-writer"
docker inspect --format '{{.State.ExitCode}} {{json .Mounts}}' "$KAN21_PREFIX-bind-writer"
docker rm "$KAN21_PREFIX-bind-writer"
cat "$KAN21_BIND/from-container.txt"
printf '%s\n' 'KAN-21: host updated after container removal' > "$KAN21_BIND/from-host.txt"
docker create --name "$KAN21_PREFIX-bind-reader" --network none --mount "type=bind,source=$KAN21_BIND,target=/data,readonly" "$KAN21_IMAGE" sh -c 'cat /data/from-host.txt /data/from-container.txt; if touch /data/should-not-exist.txt 2>/dev/null; then exit 1; else echo "Read-only mount rejected write"; fi'
docker start -a "$KAN21_PREFIX-bind-reader"
docker inspect --format '{{.State.ExitCode}} {{json .Mounts}}' "$KAN21_PREFIX-bind-reader"
docker rm "$KAN21_PREFIX-bind-reader"
```

Expect the original host marker in the writer; the container-created file on the
host; then the updated host marker and container marker in the new reader. The
read-only write is rejected and no `should-not-exist.txt` is created. `Mounts`
shows `Type: bind`, your absolute host directory, `/data`, and reader `RW: false`.
`--mount` fails if the bind source is missing, rather than creating it silently.
The validated run also dropped capabilities and disabled privilege escalation;
see its exact transcript. Alpine runs as root for this small file-I/O lab, so
filesystem ownership/UID mapping must be considered before using these patterns
for non-root applications. No broad permission changes are part of this lab.

## Comparison

| Property | Writable layer | Named volume | Bind mount |
|---|---|---|---|
| Lifetime | One container | Independent of containers | Host directory |
| Fresh container recovers data | No | Attach same volume | Attach same directory |
| Location management | Container runtime | Docker | Explicit host path |
| Typical lab use | Disposable scratch files | Persistent application data | Development/shared files |
| Main caution | Lost on removal | Needs explicit backups/lifecycle | Writes affect host files |

## Cleanup and hands-on review

The commands above remove only their exact temporary containers. If interrupted,
inspect the exact name/status before removing only a container you created for
this walkthrough. `docker rm` refuses a running container; do not force cleanup
of a name you have not verified. Never prune or remove other containers, images,
volumes, or networks. Do not run `docker volume rm` here: preserve the named
volume and bind files for review. Do not delete the bind directory. No staging,
commit, push, or pull-request action is included.

References: [Docker volumes](https://docs.docker.com/engine/storage/volumes/) and
[Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/).
