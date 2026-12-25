# Hindsight Hermes Plugin Fork (Opt-In Project Scoping)

This repository tracks the official Hermes plugin at
`hindsightai/hindsight:hindsight-integrations/hermes` (also published as
`vectorize-io/hindsight`) and places that tree at the repository root so Hermes
installs it as a clean git plugin. A root-level checkout avoids the `#subdir`
provenance drift in
[NousResearch/hermes-agent#126910](https://github.com/NousResearch/hermes-agent/issues/126910)
and keeps local scoping across `hermes plugins update`.

The GitHub repository for this fork is
[willbohn/hermes-plugin-hindsight](https://github.com/willbohn/hermes-plugin-hindsight).
`hindsight-integrations/hermes` is the upstream path, not a separate GitHub
repository.

## Why this fork exists

Upstream 2.1.3 provides `{project}` templates and resolves gateway session folders
through Hermes Relay ([#7494](https://github.com/hindsightai/hindsight/pull/7494)).
This fork uses the same resolver at read and write time when `project_scoping` is
on and a shared bank has no explicit folder. It does not use the gateway's launch
directory.

With `project_scoping: true` (off by default), live sessions and batch writes use
`project:<repo>` or, outside a project, `scope:unassigned`. Linked worktrees share
the main repository name. Non-Git folders can use an `AGENTS.md` root. Use
`scope:global` for shared preferences.

`hindsight_recall` and `hindsight_reflect` default to `scope=current` (the project
plus shared preferences). Pass `project` to name another repository with
`current`, `scope=global` for preferences only, or `scope=all` to remove the
project filter. These tags guide retrieval, not access control.

The plugin name remains `hindsight`. Installing this fork replaces the catalog
plugin in the same Hermes plugin slot. Config and banks are unchanged.

## Branch layout

- `upstream` — verbatim mirror of `hindsightai/hindsight:hindsight-integrations/hermes`,
  plus the `LICENSE` from that repository's root.
- `feat/project-scoping` — single clean linear commit on top of `upstream`, always
  rebasable and suitable for upstream PRs. Fork-only files live on this commit.
- `main` — default branch installed by Hermes. Updated strictly via fast-forward
  (or a 2-parent merge commit whose tree equals `feat/project-scoping^{tree}`), so
  `hermes plugins update` (`git pull --ff-only`) always fast-forwards cleanly
  across every profile without force-reinstalls.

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

Fork-only paths (`FORK.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`,
`NOTICE`, `project_scope.py`, `scripts/`, `tests/test_project_scope.py`) are
absent from `upstream`, so an upstream sync does not overwrite them.

Shared files that this fork edits (`README.md`, `LICENSE`, `__init__.py`,
`tests/test_sessions.py`) can conflict when upstream changes the same hunks.
After `git rebase upstream`, restore the fork notes in `README.md`, keep both
copyright lines in `LICENSE`, and re-run the tests before publishing `main`.

Do not land documentation or feature commits only on `main`. The next
`publish-main.sh` replaces `main`'s tree with `feat/project-scoping`'s tree.

After pushing, every profile installed from this repo picks up the update on the
next `hermes plugins update`.

## Returning to upstream catalog `hindsight`

If upstream's templates cover your scoping needs, switch any profile back to the
official Hermes Plugin Catalog in one command (your
`$HERMES_HOME/hindsight/config.json` is preserved):

```bash
hermes -p <profile> plugins install hindsight --force --yes-deps --enable
```

## License

MIT. The `upstream` branch keeps the upstream `LICENSE` copied by
`scripts/sync-upstream.sh` (`Copyright (c) 2025 Vectorize AI, Inc.`). On
`feat/project-scoping` and `main`, `LICENSE` keeps that notice and the MIT terms
unchanged and adds `Copyright (c) 2026 William Bohn` for the fork modifications.
See [NOTICE](NOTICE).
