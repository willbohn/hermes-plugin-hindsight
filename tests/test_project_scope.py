"""Opt-in project scoping for shared Hindsight banks."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import hindsight_hermes as hs
from hindsight_hermes import HindsightMemoryProvider
from hindsight_hermes.project_scope import GLOBAL_TAG, UNASSIGNED_TAG, project_from_cwd, read_tags, retain_scope


def _make_git_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=path, check=True)
    return path


def test_project_from_cwd_resolves_git_repo_and_worktree(tmp_path: Path) -> None:
    main_repo = _make_git_repo(tmp_path / "acme-app")
    (main_repo / "README.md").write_text("hi\n", encoding="utf-8")
    subprocess.run(["git", "add", "README.md"], cwd=main_repo, check=True)
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-q", "-m", "init"],
        cwd=main_repo,
        check=True,
    )
    wt = tmp_path / "wt-feature"
    subprocess.run(["git", "worktree", "add", "-q", "-b", "feat", str(wt)], cwd=main_repo, check=True)

    assert project_from_cwd(str(main_repo)) == ("project:acme-app", str(main_repo.resolve()))
    assert project_from_cwd(str(wt)) == ("project:acme-app", str(main_repo.resolve()))


def test_project_from_cwd_falls_back_to_agents_md(tmp_path: Path) -> None:
    proj = tmp_path / "non-git-proj"
    nested = proj / "sub" / "dir"
    nested.mkdir(parents=True)
    (proj / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
    assert project_from_cwd(str(nested)) == ("project:non-git-proj", str(proj.resolve()))


def test_read_tags_and_retain_scope_validation() -> None:
    assert read_tags("project:demo") == [GLOBAL_TAG, "project:demo"]
    assert read_tags("project:demo", scope="global") == [GLOBAL_TAG]
    assert read_tags("project:demo", scope="all") is None
    assert read_tags(None, project="other") == [GLOBAL_TAG, "project:other"]
    assert retain_scope([], "project:demo") == ["project:demo"]
    assert retain_scope([], None) == [UNASSIGNED_TAG]
    assert retain_scope([GLOBAL_TAG], "project:demo") == [GLOBAL_TAG]
    with pytest.raises(ValueError):
        retain_scope([GLOBAL_TAG, "project:demo"], "project:demo")
    with pytest.raises(ValueError):
        read_tags("project:demo", scope="global", project="other")


def test_project_scope_prefers_explicit_folder_and_never_uses_process_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = _make_git_repo(tmp_path / "explicit")
    monkeypatch.chdir(repo)
    relay = MagicMock()
    relay.resolve_relay_scope_cwds.return_value = ("", "")
    with patch.dict(sys.modules, {"agent.relay_cwd": relay}), patch.object(
        hs, "_load_config", return_value={"bank_id": "main", "project_scoping": True}
    ):
        p = HindsightMemoryProvider()
        p.initialize("explicit", cwd=str(repo))
        assert p._build_retain_kwargs("fact")["tags"] == ["project:explicit"]
        relay.resolve_relay_scope_cwds.assert_not_called()
        p.initialize("no-folder")
        assert p._build_retain_kwargs("fact")["tags"] == [UNASSIGNED_TAG]
        relay.resolve_relay_scope_cwds.assert_called_once_with(None, "", "no-folder", "memory")
        assert project_from_cwd(".") == (None, None)
        p.shutdown()


def test_provider_project_scoping_resolves_late_session_cwd_and_scopes_tools(tmp_path: Path) -> None:
    repo = _make_git_repo(tmp_path / "desktop-proj")
    p = HindsightMemoryProvider()
    p._config = {"mode": "local_external", "bank_id": "main", "project_scoping": True}
    p._apply_connection_settings(p._config)
    p._apply_retain_settings(p._config)
    p._apply_recall_settings(p._config)

    # Simulate Desktop/Gateway initializing before session_cwd is set, then binding later.
    fake_mod = MagicMock()
    fake_mod.resolve_relay_scope_cwds.return_value = (str(repo), "")
    with patch.dict(sys.modules, {"agent.relay_cwd": fake_mod}):
        item = p._build_retain_kwargs("fact", tags=["session:s1"])
        assert item["metadata"]["cwd"] == item["metadata"]["project_root"] == str(repo.resolve())
        assert "project:desktop-proj" in item["tags"]
        assert "session:s1" in item["tags"]
        assert item["observation_scopes"] == [["project:desktop-proj"]]

        client = MagicMock()
        client.arecall = AsyncMock(return_value=MagicMock(results=[]))
        client.areflect = AsyncMock(return_value=MagicMock(text="ok"))
        with patch.object(p, "_run_hindsight_operation", side_effect=lambda fn, **kw: hs._run_sync(fn(client), 5)):
            p._recall("q")
            _, call_kw = client.arecall.call_args
            assert call_kw["tags"] == [GLOBAL_TAG, "project:desktop-proj"]
            assert call_kw["tags_match"] == "any_strict"

            p.handle_tool_call("hindsight_recall", {"query": "q", "scope": "all"})
            _, call_kw = client.arecall.call_args
            assert "tags" not in call_kw
            assert call_kw["types"] == ["observation", "world", "experience"]

            p.handle_tool_call("hindsight_reflect", {"query": "q", "scope": "global"})
            _, r_kw = client.areflect.call_args
            assert r_kw["tags"] == [GLOBAL_TAG]
            assert r_kw["tags_match"] == "any_strict"

            for name, operation in [("hindsight_recall", client.arecall), ("hindsight_reflect", client.areflect)]:
                p.handle_tool_call(name, {"query": "q", "project": "other"})
                assert operation.call_args.kwargs["tags"] == [GLOBAL_TAG, "project:other"]
            fake_mod.resolve_relay_scope_cwds.return_value = ("", "")
            p._recall("q")
            assert client.arecall.call_args.kwargs["tags"] == [GLOBAL_TAG]
            assert p._build_retain_kwargs("fact")["tags"] == [UNASSIGNED_TAG]

    schemas = {s["name"]: s for s in p.get_tool_schemas()}
    assert "scope" in schemas["hindsight_recall"]["parameters"]["properties"]
    assert "project" in schemas["hindsight_reflect"]["parameters"]["properties"]
    assert "hindsight_search_pages" in schemas
    assert "scope" not in schemas["hindsight_search_pages"]["parameters"]["properties"]
