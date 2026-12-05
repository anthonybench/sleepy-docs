#!/bin/zsh

# Format the codebase
#
# Formats shell scripts with shfmt, Python with black, and Markdown with
# prettier.
#
# Usage:
#     ./tools/format.sh

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

shfmt -w "${ROOT_DIR}"/tools/*.sh
black "${ROOT_DIR}/sleepydocs" "${ROOT_DIR}/tests"
prettier --write "${ROOT_DIR}/README.md" "${ROOT_DIR}/AGENTS.md" "${ROOT_DIR}/docs/**/*.md"
