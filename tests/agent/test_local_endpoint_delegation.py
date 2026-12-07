"""Delegation batches on local endpoints run one child at a time unless the user set a concurrency cap."""

import types
from unittest.mock import patch

from agent.subagents.spawn import _parallel_children


def _route(base_url):
    return types.SimpleNamespace(creds={"base_url": base_url})


@patch("agent.subagents.config._load_config", return_value={})
def test_all_local_routes_run_serially(_cfg):
    routes = [_route("http://127.0.0.1:11434/v1"), _route("http://localhost:8080/v1"), _route("http://ollama:11434/v1")]
    assert _parallel_children(routes, 10) == 1


@patch("agent.subagents.config._load_config", return_value={})
def test_remote_routes_keep_default(_cfg):
    assert _parallel_children([_route("https://api.openai.com/v1")], 10) == 10


@patch("agent.subagents.config._load_config", return_value={})
def test_mixed_routes_keep_default(_cfg):
    assert _parallel_children([_route("http://127.0.0.1:11434/v1"), _route("https://openrouter.ai/api/v1")], 10) == 10


@patch("agent.subagents.config._load_config", return_value={"max_concurrent_children": 4})
def test_explicit_setting_wins_on_local(_cfg):
    assert _parallel_children([_route("http://127.0.0.1:11434/v1")], 4) == 4


@patch("agent.subagents.config._load_config", return_value={})
def test_missing_base_url_is_not_local(_cfg):
    assert _parallel_children([_route(None)], 10) == 10
