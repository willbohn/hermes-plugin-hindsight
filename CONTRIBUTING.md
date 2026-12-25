# Contributing

This repository is a rebasable fork of the official Hermes Hindsight plugin. It
is not the Hindsight monorepo, and it is not the Hermes plugin catalog.

## Where a change belongs

- **Upstream plugin bugs and features** that should ship to every catalog user:
  report or propose them on
  [hindsightai/hindsight](https://github.com/hindsightai/hindsight). That project
  currently does not take outside pull requests; use its issue tracker.
- **Fork-only work** (`project_scoping`, session-folder scoping, rebase scripts,
  and this repository's docs): open a pull request against
  [willbohn/hermes-plugin-hindsight](https://github.com/willbohn/hermes-plugin-hindsight).
- **Security reports** that affect the official plugin or the Hindsight server:
  follow upstream [SECURITY.md](https://github.com/hindsightai/hindsight/blob/main/SECURITY.md).
  Fork-only issues can be filed on this repository; see [SECURITY.md](SECURITY.md).

## Development setup

```bash
git clone https://github.com/willbohn/hermes-plugin-hindsight.git
cd hermes-plugin-hindsight
bash scripts/run-tests.sh -v
```

`scripts/run-tests.sh` is the supported test entry point. It copies the tree to a
directory whose name has no hyphen, then runs `uv run --group dev pytest`.
Hermes Agent is not on PyPI; `tests/conftest.py` stubs the Hermes interfaces.

There is no Ruff, formatter, or type-checker config in this plugin tree. Match
the surrounding code.

## Branch and rebase policy

Read [FORK.md](FORK.md) before changing branches.

1. Keep `upstream` a verbatim copy of the upstream plugin plus the root
   `LICENSE`. Refresh it with `bash scripts/sync-upstream.sh main`.
2. Keep fork changes on `feat/project-scoping` as one linear commit on top of
   `upstream`.
3. Rebase that branch onto `upstream` after every sync. If `README.md` or
   `LICENSE` conflict, restore the fork install notes and both copyright lines.
4. Publish `main` only with `bash scripts/publish-main.sh`. Never force-push
   `main`.
5. Force-with-lease is allowed only on `feat/project-scoping` after a rebase.

Do not commit fork docs or feature work only to `main`. The next publish
replaces `main`'s tree with the feature branch tree.

## What to leave aligned with upstream

- `plugin.yaml` `name: hindsight` — Hermes installs and updates this plugin
  under that name.
- `pyproject.toml` package name `hermes-plugin-hindsight`, version, and
  `license = { text = "MIT" }`.
- Upstream copyright and MIT permission notice in `LICENSE`.

Changing the plugin name would make this a different Hermes plugin and would
break `memory.provider: hindsight` for existing profiles.
