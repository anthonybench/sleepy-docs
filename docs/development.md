# Development

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```sh
uv venv
uv pip install -e ".[dev]"
uv pip install -e ../convert      # optional: develop against a local sleepyconvert
./tools/dev.sh                    # serves examples/library on :8734
```

`./tools/dev.sh <folder>` serves another folder. Library edits show up live;
restart after code changes (static files are re-read on refresh).

## Tests

```sh
./tools/test.sh                   # = uv run pytest
```

| File                        | Covers                                        |
| --------------------------- | --------------------------------------------- |
| `tests/test_library.py`     | scanning, search, folder listing, path safety |
| `tests/test_conversions.py` | cache keys, invalidation, pruning, failures   |
| `tests/test_web.py`         | API, rendering, sanitizing, raw/EPUB routes   |
| `tests/test_opds.py`        | feed structure, browse, search                |
| `tests/test_kobo.py`        | the stock-browser page                        |

`tests/conftest.py` builds a small library in a temp folder and a `TestClient`
with the watcher and pre-warm disabled.

## Tools

| Script                     | Does                                          |
| -------------------------- | --------------------------------------------- |
| `tools/dev.sh`             | run locally                                   |
| `tools/test.sh`            | run tests                                     |
| `tools/format.sh`          | shfmt + black + prettier                      |
| `tools/vendor_convert.sh`  | build a local sleepyconvert wheel for Docker  |

## Conventions

See [AGENTS.md](../AGENTS.md).
