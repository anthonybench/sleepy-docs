# Getting started

SleepyDocs turns a folder into a library. This page exercises the Markdown
renderer: headings, lists, tables, code, images and admonitions.

## Contents

1. [Install](#install)
2. [Configure](#configure)
3. [Read on a Kobo](#read-on-a-kobo)

![The SleepyDocs moon](images/moon.svg)

## Install

Run the container with your documents mounted at `/library`:

```yaml
services:
  sleepydocs:
    image: sleepydocs:latest
    ports: ["8734:8734"]
    volumes:
      - ./docs:/library:ro
      - sleepydocs-cache:/cache
```

!!! tip "Read-only is fine"
    SleepyDocs never writes to the library, only to its cache.

## Configure

| Variable                | Default      | Meaning                      |
| ----------------------- | ------------ | ---------------------------- |
| `SLEEPYDOCS_LIBRARY`    | `/library`   | Folder to serve              |
| `SLEEPYDOCS_CACHE`      | `/cache`     | Converted EPUBs live here    |
| `SLEEPYDOCS_PREWARM`    | `true`       | Convert everything up front  |

A Python snippet, for good measure:

```python
def greet(name: str) -> str:
    """Say hello."""
    return f"Hello, {name}!"  # friendly

print(greet("Kobo"))
```

## Read on a Kobo

Add `http://<server>:8734/opds` as an OPDS catalog in KOReader. See
[the HTTP reference](../reference/http-status.html) for something different.

---

*Emphasis*, **strong**, ~~struck~~ (not supported), and `inline code`.
