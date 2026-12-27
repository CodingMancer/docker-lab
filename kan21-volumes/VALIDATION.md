# KAN-21 validation record

Validated on Docker Desktop context `desktop-linux`.
Alpine release: `3.21.10`. Image digest: `alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab`. No pull, build or image retag performed.

Existing `kan21-data` volume and `kan21-test` container predated this run and were left untouched. New lab volume: `kan21-volumes-data`.

## Host actions

Created `kan21-volumes/bind-data/`. Wrote `from-host.txt` as `KAN-21: created on the host\n`, then changed it after bind-writer removal to `KAN-21: host updated after container removal\n`. Verified host file `from-container.txt` contains `KAN-21: created in the container\n`.

## Exact Docker command transcript

Container IDs below are run-specific. All commands exited 0. Inspect output shows reader mounts are read-only.

```console
$ docker image inspect alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab --format '{{.Id}}'
sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab
```

```console
$ docker run --rm --network none --name kan21-volumes-version alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab cat /etc/alpine-release
3.21.10
```

```console
$ docker volume create --label lab=KAN-21 --label purpose=persistence-demo kan21-volumes-data
kan21-volumes-data
```

```console
$ docker volume inspect kan21-volumes-data
[
    {
        "CreatedAt": "2026-12-25T18:21:16Z",
        "Driver": "local",
        "Labels": {
            "lab": "KAN-21",
            "purpose": "persistence-demo"
        },
        "Mountpoint": "/var/lib/docker/volumes/kan21-volumes-data/_data",
        "Name": "kan21-volumes-data",
        "Options": null,
        "Scope": "local"
    }
]
```

```console
$ docker create --name kan21-volumes-layer-writer --network none --cap-drop ALL --security-opt no-new-privileges=true alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab sh -c 'printf '"'"'%s\n'"'"' '"'"'KAN-21: writable layer only'"'"' > /tmp/kan21-layer.txt; cat /tmp/kan21-layer.txt'
0ba68ff49ec11567e31b66538e1b800a2797be6405f1071c108881e8649bae38
```

```console
$ docker start -a kan21-volumes-layer-writer
KAN-21: writable layer only
```

```console
$ docker inspect --format '{{.State.ExitCode}}' kan21-volumes-layer-writer
0
```

```console
$ docker inspect --format '{{json .Mounts}}' kan21-volumes-layer-writer
[]
```

```console
$ docker rm kan21-volumes-layer-writer
kan21-volumes-layer-writer
```

```console
$ docker create --name kan21-volumes-layer-reader --network none --cap-drop ALL --security-opt no-new-privileges=true alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab sh -c 'test ! -e /tmp/kan21-layer.txt && printf '"'"'%s\n'"'"' '"'"'Layer file absent in new container'"'"''
eebda5bef6f79bea12b797edb893b7240423f6fe40ef35291ee5c03affce405b
```

```console
$ docker start -a kan21-volumes-layer-reader
Layer file absent in new container
```

```console
$ docker inspect --format '{{.State.ExitCode}}' kan21-volumes-layer-reader
0
```

```console
$ docker inspect --format '{{json .Mounts}}' kan21-volumes-layer-reader
[]
```

```console
$ docker rm kan21-volumes-layer-reader
kan21-volumes-layer-reader
```

```console
$ docker create --name kan21-volumes-volume-writer --network none --cap-drop ALL --security-opt no-new-privileges=true --mount type=volume,source=kan21-volumes-data,target=/data alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab sh -c 'printf '"'"'%s\n'"'"' '"'"'KAN-21: named volume persists'"'"' > /data/persistent.txt; cat /data/persistent.txt'
9163c6c18344c55b2bc0e7366a47565a4b39894fd7d9adb0a1ea6aae591cd9a4
```

```console
$ docker start -a kan21-volumes-volume-writer
KAN-21: named volume persists
```

```console
$ docker inspect --format '{{.State.ExitCode}}' kan21-volumes-volume-writer
0
```

```console
$ docker inspect --format '{{json .Mounts}}' kan21-volumes-volume-writer
[{"Type":"volume","Name":"kan21-volumes-data","Source":"/var/lib/docker/volumes/kan21-volumes-data/_data","Destination":"/data","Driver":"local","Mode":"z","RW":true,"Propagation":""}]
```

```console
$ docker rm kan21-volumes-volume-writer
kan21-volumes-volume-writer
```

```console
$ docker create --name kan21-volumes-volume-reader --network none --cap-drop ALL --security-opt no-new-privileges=true --mount type=volume,source=kan21-volumes-data,target=/data,readonly alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab sh -c 'cat /data/persistent.txt'
4ec15307ac594660347d11691e4924ce266a121101f6921813fabea83bcfadaf
```

```console
$ docker start -a kan21-volumes-volume-reader
KAN-21: named volume persists
```

```console
$ docker inspect --format '{{.State.ExitCode}}' kan21-volumes-volume-reader
0
```

```console
$ docker inspect --format '{{json .Mounts}}' kan21-volumes-volume-reader
[{"Type":"volume","Name":"kan21-volumes-data","Source":"/var/lib/docker/volumes/kan21-volumes-data/_data","Destination":"/data","Driver":"local","Mode":"z","RW":false,"Propagation":""}]
```

```console
$ docker rm kan21-volumes-volume-reader
kan21-volumes-volume-reader
```

```console
$ docker create --name kan21-volumes-bind-writer --network none --cap-drop ALL --security-opt no-new-privileges=true --mount type=bind,source=/Users/USERNAME/docker-lab/kan21-volumes/bind-data,target=/data alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab sh -c 'cat /data/from-host.txt; printf '"'"'%s\n'"'"' '"'"'KAN-21: created in the container'"'"' > /data/from-container.txt'
2c641a521eaaeabc281f6241164dacebdd4216a35cec285202bbad3eb8ba1cde
```

```console
$ docker start -a kan21-volumes-bind-writer
KAN-21: created on the host
```

```console
$ docker inspect --format '{{.State.ExitCode}}' kan21-volumes-bind-writer
0
```

```console
$ docker inspect --format '{{json .Mounts}}' kan21-volumes-bind-writer
[{"Type":"bind","Source":"/Users/USERNAME/docker-lab/kan21-volumes/bind-data","Destination":"/data","Mode":"","RW":true,"Propagation":"rprivate"}]
```

```console
$ docker rm kan21-volumes-bind-writer
kan21-volumes-bind-writer
```

```console
$ docker create --name kan21-volumes-bind-reader --network none --cap-drop ALL --security-opt no-new-privileges=true --mount type=bind,source=/Users/USERNAME/docker-lab/kan21-volumes/bind-data,target=/data,readonly alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab sh -c 'cat /data/from-host.txt /data/from-container.txt; if touch /data/should-not-exist.txt 2>/dev/null; then exit 1; else printf '"'"'%s\n'"'"' '"'"'Read-only mount rejected write'"'"'; fi'
69b6b5b4abdfc274f1ebc6276aafea20d91266a849f00e9900afe5e4a73c32ea
```

```console
$ docker start -a kan21-volumes-bind-reader
KAN-21: host updated after container removal
KAN-21: created in the container
Read-only mount rejected write
```

```console
$ docker inspect --format '{{.State.ExitCode}}' kan21-volumes-bind-reader
0
```

```console
$ docker inspect --format '{{json .Mounts}}' kan21-volumes-bind-reader
[{"Type":"bind","Source":"/Users/USERNAME/docker-lab/kan21-volumes/bind-data","Destination":"/data","Mode":"","RW":false,"Propagation":"rprivate"}]
```

```console
$ docker rm kan21-volumes-bind-reader
kan21-volumes-bind-reader
```

```console
$ docker volume inspect kan21-volumes-data --format '{{.Name}} {{.Driver}} {{json .Labels}}'
kan21-volumes-data local {"lab":"KAN-21","purpose":"persistence-demo"}
```

## Results

- Container-only file absent from a fresh container.
- Named-volume file recovered after original container removal.
- Bind-mounted host file visible in container; container-created file visible on host.
- A later host edit visible in a new container; read-only mount rejected writes.
- All temporary KAN-21 containers removed; `kan21-volumes-data` and both bind files preserved.
- Existing container identities/status/start times, image IDs, networks and prior volume names unchanged.
- All tracked KAN-19/KAN-20 files byte-identical to HEAD. No staged changes.
