# SleepyDocs container image.
#
# Wheels placed in ./vendor/ are installed before the project, which lets you
# build against an unreleased sleepyconvert (see tools/vendor_convert.sh).

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    SLEEPYDOCS_LIBRARY=/library \
    SLEEPYDOCS_CACHE=/cache \
    SLEEPYDOCS_PORT=8734

WORKDIR /app

COPY vendor/ /tmp/vendor/
RUN if ls /tmp/vendor/*.whl >/dev/null 2>&1; then pip install /tmp/vendor/*.whl; fi \
    && rm -rf /tmp/vendor

COPY pyproject.toml README.md LICENSE ./
COPY sleepydocs ./sleepydocs
RUN pip install . \
    && useradd --uid 1000 --user-group --no-create-home sleepydocs \
    && mkdir -p /library /cache \
    && chown sleepydocs:sleepydocs /cache

USER sleepydocs
VOLUME ["/cache"]
EXPOSE 8734

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"SLEEPYDOCS_PORT\"]}/api/health', timeout=4)"

CMD ["sleepydocs"]
