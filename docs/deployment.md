# Deployment

## Docker Compose

`compose.yml` at the repo root is the reference deployment:

```sh
mkdir library               # the magic folder
docker compose up -d --build
```

- `./library` → `/library`, mounted **read-only**. Point it anywhere, e.g. an
  existing share: `- /srv/share/docs:/library:ro`.
- `sleepydocs-cache` → `/cache`, a named volume for converted EPUBs. Deleting it
  is safe.
- Port 8734. Change the left side of `"8734:8734"` to publish elsewhere.

## Permissions

The container runs as UID/GID 1000. It only needs **read** access to the library
(files must be world-readable or owned by 1000) and **write** access to the
cache. To use a bind-mounted cache instead of the named volume, `chown 1000:1000`
it first, or run as your own user with `user: "1000:1000"` adjusted to match.

## Network shares

If the library lives on SMB/NFS and files are added from other machines, set
`SLEEPYDOCS_FORCE_POLLING: "true"` (see [watching.md](watching.md)).

## Reverse proxy

Any proxy works; forward the `Host` header so OPDS links point at the public
address. There is no built-in authentication.

## Updating

```sh
git pull && docker compose up -d --build
```

The cache survives updates. A new sleepyconvert version re-converts documents
lazily (cache keys include its version) and prunes the old outputs.

## Testing unreleased sleepyconvert changes

```sh
./tools/vendor_convert.sh ../convert && docker compose up -d --build
```

Delete `vendor/*.whl` to go back to the PyPI release. See
[sleepyconvert.md](sleepyconvert.md).
