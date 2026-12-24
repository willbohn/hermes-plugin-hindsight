#!/usr/bin/env bash
# Run the full pytest suite cleanly even when the repo checkout directory contains hyphens.
set -euo pipefail

repo_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/hindsight-pytest.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
cp -a "$repo_root" "$tmp/hindsight_hermes_pkg"

cd "$tmp/hindsight_hermes_pkg"
env -u PYTHONPATH -u PYTHONHOME -u VIRTUAL_ENV uv run --group dev pytest tests/ "$@"
