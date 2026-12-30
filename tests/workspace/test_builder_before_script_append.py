"""Regression tests for before_script failures when appending to a session."""

from __future__ import annotations

import typing as t

import pytest
from libtmux.test.temporary import temp_session

from tests.constants import FIXTURE_PATH
from tests.fixtures import utils as test_utils
from tmuxp import exc
from tmuxp._internal.config_reader import ConfigReader
from tmuxp.workspace import loader
from tmuxp.workspace.builder import WorkspaceBuilder

if t.TYPE_CHECKING:
    from libtmux.server import Server


def test_before_script_error_does_not_kill_session_on_append(
    server: Server,
) -> None:
    """Keep existing session alive when before_script fails with append=True."""
    config_script_fails = test_utils.read_workspace_file(
        "workspace/builder/config_script_fails.yaml",
    )
    script_failed_sh = FIXTURE_PATH / "script_failed.sh"
    assert script_failed_sh.exists()

    yaml_workspace = config_script_fails.format(script_failed=script_failed_sh)
    workspace = ConfigReader._load(fmt="yaml", content=yaml_workspace)
    workspace = loader.expand(workspace)
    workspace = loader.trickle(workspace)

    builder = WorkspaceBuilder(session_config=workspace, server=server)

    with temp_session(server) as sess:
        session_name = sess.name
        assert session_name is not None

        with pytest.raises(exc.BeforeLoadScriptError):
            builder.build(session=sess, append=True)

        assert server.has_session(session_name), (
            "Should not kill existing session if before_script fails with append=True"
        )
