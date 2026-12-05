# Hindsight Hermes Plugin Fork (Opt-In Project Scoping)

This repository tracks upstream `hindsightai/hindsight`'s `hindsight-integrations/hermes` plugin at the repository root so Hermes installs it as a clean `git` plugin (avoiding `#subdir` provenance drift from `NousResearch/hermes-agent#126910` and preserving local scoping across `hermes plugins update`).

## Why this fork exists

Upstream Hindsight 2.0.0 added `{project}` tag templates, but two gaps remain for shared-bank setups (`bank_id: "main"` with `project_scoping: true`):

1. Gateway/Desktop/Webapp sessions construct the provider before `agent.session_cwd` is set (`hindsightai/hindsight#7040`, `#7042`). This fork resolves session-scoped cwd via `agent.runtime_cwd.resolve_context_cwd()` dynamically without falling back to a gateway launch directory.
2. Opt-in `project_scoping: true` preserves `project:<repo>` / `scope:global` / `scope:unassigned` tagging, per-call `scope` (`current`/`global`/`all`) and `project` tool overrides on `hindsight_recall` and `hindsight_reflect`, and `AGENTS.md` root fallback for non-git folders.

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

Once upstream resolves `#7040`/`#7042` and covers your scoping needs, switch any profile back to the official Hermes Plugin Catalog in one command (your `$HERMES_HOME/hindsight/config.json` is preserved):

```bash
hermes -p <profile> plugins install hindsight --force --yes-deps --enable
```

## License

MIT. `LICENSE` is upstream's file, copied unchanged by `scripts/sync-upstream.sh`. The additions in this fork are released under the same license.
