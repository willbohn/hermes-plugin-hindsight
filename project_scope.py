"""Local, opt-in project scoping; tags are retrieval hygiene, not authorization."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

GLOBAL_TAG = "scope:global"
UNASSIGNED_TAG = "scope:unassigned"


def effective_cwd(explicit_cwd: str = "") -> str:
    """Resolve session-scoped cwd without falling back to a gateway launch directory.

    Prefers an explicit cwd passed to initialize(); otherwise consults Hermes's
    session-scoped runtime cwd (Desktop, Webapp, Gateway, Kanban) when available.
    Never falls back to os.getcwd(), so chat-app sessions without a folder stay
    unassigned rather than inheriting the gateway process's launch folder.
    """
    cleaned = (explicit_cwd or "").strip()
    if cleaned:
        return cleaned
    try:
        from agent.runtime_cwd import resolve_context_cwd

        resolved = resolve_context_cwd()
        if resolved is not None:
            return str(resolved)
    except Exception:
        pass
    return ""


def project_from_cwd(cwd: str) -> tuple[str | None, str | None]:
    """Use verified git/AGENTS roots, never infer project identity from prose."""
    if not cwd or not Path(cwd).is_dir():
        return None, None
    path = Path(cwd).resolve()
    if path == Path.home().resolve():
        return None, None
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--show-toplevel", "--git-common-dir"],
            capture_output=True,
            text=True,
            timeout=2,
            check=True,
            env=env,
        )
        root_text, common_text = result.stdout.strip().splitlines()
        root = Path(root_text).resolve()
        common = Path(common_text)
        if not common.is_absolute():
            common = (path / common).resolve()
        if common.name == ".git":
            root = common.parent  # worktrees share the main repository's identity
        if root == Path.home().resolve():
            return None, None
        return "project:" + root.name, str(root)
    except (OSError, ValueError, subprocess.SubprocessError):
        profile_home = Path(os.environ.get("HERMES_HOME", str(Path.home() / ".hermes"))).resolve()
        for root in (path, *path.parents):
            if root in {Path.home().resolve(), profile_home} or root == root.parent:
                break
            if (root / "AGENTS.md").is_file():
                return "project:" + root.name, str(root)
    return None, None


def read_tags(project_tag: str | None, *, scope: str = "current", project: str | None = None) -> list[str] | None:
    if scope not in {"current", "global", "all"}:
        raise ValueError("scope must be current, global, or all")
    if project is not None:
        if scope != "current" or not project.strip() or any(c in project for c in "/\\\n\r"):
            raise ValueError("project requires scope=current and a repository root name")
        return [GLOBAL_TAG, "project:" + project.strip()]
    if scope == "all":
        return None
    return [GLOBAL_TAG] + ([project_tag] if scope == "current" and project_tag else [])


def retain_scope(tags: list[str], project_tag: str | None) -> list[str]:
    projects = [t for t in tags if t.startswith("project:")]
    if len(projects) > 1 or (projects and GLOBAL_TAG in tags):
        raise ValueError("Retain requires one project OR scope:global, not both")
    if projects:
        return projects
    if GLOBAL_TAG in tags:
        return [GLOBAL_TAG]
    return [project_tag or UNASSIGNED_TAG]
