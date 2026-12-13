#!/usr/bin/env bash
# Refresh the 'upstream' branch from hindsightai/hindsight (hindsight-integrations/hermes),
# plus the LICENSE from that repository's root.
set -euo pipefail

repo_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
up_url=${HINDSIGHT_UPSTREAM_URL:-https://github.com/hindsightai/hindsight.git}
up_ref=${1:-main}

if ! git -C "$repo_root" diff --quiet || ! git -C "$repo_root" diff --cached --quiet; then
    printf 'ERROR: working tree has uncommitted changes; commit or clean first.\n' >&2
    exit 1
fi

prev_branch=$(git -C "$repo_root" rev-parse --abbrev-ref HEAD)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/hindsight-sync.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT

git clone --quiet --depth 1 --filter=blob:none --no-checkout --branch "$up_ref" "$up_url" "$tmp/upstream"
git -C "$tmp/upstream" sparse-checkout init --cone
git -C "$tmp/upstream" sparse-checkout set hindsight-integrations/hermes
git -C "$tmp/upstream" checkout --quiet HEAD
up_sha=$(git -C "$tmp/upstream" rev-parse HEAD)
short_sha=${up_sha:0:12}

git -C "$repo_root" checkout --quiet upstream
find "$repo_root" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf -- {} +
cp -a "$tmp/upstream/hindsight-integrations/hermes/". "$repo_root/"
# The plugin folder has no licence file of its own; the MIT text that covers it is at the
# root of hindsightai/hindsight. A copy of MIT code has to carry it.
cp "$tmp/upstream/LICENSE" "$repo_root/LICENSE"
git -C "$repo_root" add -A

if git -C "$repo_root" diff --cached --quiet; then
    printf 'upstream branch is already up to date with hindsightai/hindsight@%s.\n' "$short_sha"
else
    git -C "$repo_root" commit -m "chore: sync upstream hindsight-integrations/hermes @ $short_sha"
    printf 'Updated upstream branch to hindsightai/hindsight@%s.\n' "$short_sha"
fi

git -C "$repo_root" checkout --quiet "$prev_branch"
printf 'Next: git checkout feat/project-scoping && git rebase upstream && pytest tests/\n'
