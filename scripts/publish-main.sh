#!/usr/bin/env bash
# Advance 'main' to the exact tree of 'feat/project-scoping' as a fast-forwardable merge commit
# so `hermes plugins update` (which runs `git pull --ff-only`) never breaks across profiles.
set -euo pipefail

repo_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
feature_branch=${1:-feat/project-scoping}
main_branch=${2:-main}

if ! git -C "$repo_root" diff --quiet || ! git -C "$repo_root" diff --cached --quiet; then
    printf 'ERROR: working tree has uncommitted changes; commit or clean first.\n' >&2
    exit 1
fi

feat_sha=$(git -C "$repo_root" rev-parse --verify "refs/heads/$feature_branch")
up_sha=$(git -C "$repo_root" rev-parse --short=12 refs/heads/upstream 2>/dev/null || printf 'unknown')

if ! git -C "$repo_root" show-ref --verify --quiet "refs/heads/$main_branch"; then
    git -C "$repo_root" branch "$main_branch" "$feat_sha"
    printf 'Initialized %s at %s (%s).\n' "$main_branch" "${feat_sha:0:12}" "$feature_branch"
    exit 0
fi

main_sha=$(git -C "$repo_root" rev-parse --verify "refs/heads/$main_branch")
if [[ "$(git -C "$repo_root" rev-parse "$main_sha^{tree}")" == "$(git -C "$repo_root" rev-parse "$feat_sha^{tree}")" ]]; then
    printf '%s already matches %s tree; nothing to publish.\n' "$main_branch" "$feature_branch"
    exit 0
fi

if git -C "$repo_root" merge-base --is-ancestor "$main_sha" "$feat_sha"; then
    git -C "$repo_root" update-ref "refs/heads/$main_branch" "$feat_sha" "$main_sha"
    printf 'Fast-forwarded %s to %s.\n' "$main_branch" "${feat_sha:0:12}"
    exit 0
fi

new_commit=$(git -C "$repo_root" commit-tree "$feat_sha^{tree}" -p "$main_sha" -p "$feat_sha" \
    -m "chore: publish rebased $feature_branch onto upstream ($up_sha)")
git -C "$repo_root" update-ref "refs/heads/$main_branch" "$new_commit" "$main_sha"
printf 'Published fast-forward merge %s on %s (tree == %s).\n' "${new_commit:0:12}" "$main_branch" "$feature_branch"
