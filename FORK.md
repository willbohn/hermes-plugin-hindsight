# Hindsight Hermes Plugin Fork (Opt-In Project Scoping)

This repository tracks upstream `hindsightai/hindsight`'s `hindsight-integrations/hermes` plugin at the repository root so Hermes installs it as a clean `git` plugin (avoiding `#subdir` provenance drift from `NousResearch/hermes-agent#126910` and preserving local scoping across `hermes plugins update`).

## Why this fork exists

Upstream 2.1.3 provides `{project}` templates and resolves gateway session folders through Hermes Relay ([#7494](https://github.com/hindsightai/hindsight/pull/7494)). This fork uses the same resolver at read and write time when a shared bank has no explicit folder. It does not use the gateway's launch directory.

With `project_scoping: true` (off by default), live sessions and batch writes use `project:<repo>` or, outside a project, `scope:unassigned`. Linked worktrees share the main repository name. Non-Git folders can use an `AGENTS.md` root. Use `scope:global` for shared preferences.

`hindsight_recall` and `hindsight_reflect` default to `scope=current` (the project plus shared preferences). Pass `project` to name another repository with `current`, `scope=global` for preferences only, or `scope=all` to remove the project filter. These tags guide retrieval, not access control.

## Branch layout

- `upstream` — verbatim mirror of `hindsightai/hindsight:hindsight-integrations/hermes`, plus the `LICENSE` from that repository's root.
- `feat/project-scoping` — single clean linear commit on top of `upstream`, always rebasable and suitable for upstream PRs.
- `main` — default branch installed by Hermes. Updated strictly via fast-forward (or a 2-parent merge commit whose tree equals `feat/project-scoping^{tree}`), so `hermes plugins update` (`git pull --ff-only`) always fast-forwards cleanly across every profile without force-reinstalls.

## Sync, rebase, and publish workflow

```bash
# 1. Refresh upstream branch from hindsightai/hindsight
bash scripts/sync-upstream.sh main

# 2. Rebase the clean linear feature branch and run the full test suite
git checkout feat/project-scoping
git rebase upstream
bash scripts/run-tests.sh -q

# 3. Advance main fast-forwardably to the exact rebased feature tree
bash scripts/publish-main.sh

# 4. Push (force-with-lease ONLY on the rebased feature branch; main is always FF)
git push origin upstream main
git push --force-with-lease origin feat/project-scoping
```

After pushing, every profile installed from this repo picks up the update automatically on the next `hermes plugins update` / Topgrade run.

## Returning to upstream catalog `hindsight`

If upstream's templates cover your scoping needs, switch any profile back to the official Hermes Plugin Catalog in one command (your `$HERMES_HOME/hindsight/config.json` is preserved):

```bash
hermes -p <profile> plugins install hindsight --force --yes-deps --enable
```

## License

MIT. `LICENSE` is upstream's file, copied unchanged by `scripts/sync-upstream.sh`. The additions in this fork are released under the same license.
