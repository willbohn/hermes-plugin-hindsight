# Security Policy

This repository is a fork of the official Hermes Hindsight plugin. It is not
maintained by Vectorize AI, Inc.

## Fork-only issues

Report a vulnerability that exists only in this fork's changes
(`project_scoping`, session-folder resolution, or the rebase/publish scripts)
through a private GitHub security advisory on
[willbohn/hermes-plugin-hindsight](https://github.com/willbohn/hermes-plugin-hindsight/security/advisories/new)
when that form is available, or by opening a GitHub issue if the report contains
no exploit details.

## Upstream plugin and Hindsight server

Report vulnerabilities in the official plugin, Hindsight API, or related
packages to the upstream maintainers as described in
[hindsightai/hindsight SECURITY.md](https://github.com/hindsightai/hindsight/blob/main/SECURITY.md).
Do not file those reports only on this fork.

## Supported versions

This fork tracks the upstream plugin version in `plugin.yaml` (currently 2.1.3)
on `main`. Older published trees are not maintained separately.
