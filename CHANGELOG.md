# Changelog

This fork does not publish its own version tags. `plugin.yaml` and
`pyproject.toml` keep the upstream plugin version they were rebased onto
(currently **2.1.3**). Dates below are the commit dates on this repository.

Upstream plugin history:
[hindsight.ai/oss/changelog/integrations/hermes](https://hindsight.ai/oss/changelog/integrations/hermes).

## Unreleased

- Document this fork's install path, `project_scoping`, rebase workflow, and
  license attribution so they match the code and do not point users at the
  catalog plugin by mistake.

## 2026-12-25

- Rebased onto upstream `hindsight-integrations/hermes` at `fc7ea87f381d`
  (plugin 2.1.3).
- Ported opt-in `project_scoping` onto that tree: shared-bank reads and writes
  use `project:<repo>`, `scope:global`, or `scope:unassigned`; live sessions and
  batch retains share the same folder snapshot; `hindsight_recall` and
  `hindsight_reflect` accept `scope` and `project`.
- Resolve a late-bound Hermes session folder through Relay when scoping needs it
  and `initialize()` received no `cwd`.
- Published `main` as merge `d879b4e` (pull request #1) with the same tree as
  `feat/project-scoping`.

## 2026-12-13

- Rebased the same feature onto upstream at `fe2a6ddba4b0` (plugin 2.0.0) and
  published `main` as merge `164bdc8`.

## 2026-12-05

- Created this root-level fork and the `upstream` / `feat/project-scoping` /
  `main` layout.
- First port of opt-in `project_scoping` and dynamic session `cwd` onto upstream
  at `268d862d93d9`.
