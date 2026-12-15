"""BDD scenarios mirroring tests/bdd/mcp_server.feature."""
import pytest
from pytest_bdd import given, parsers, scenario, then, when

from mcp_practice.server import McpServer


@pytest.fixture()
def state():
    return {"srv": McpServer()}


@scenario("mcp_server.feature", "Successful handshake and tool call")
def test_ok(): pass


@scenario("mcp_server.feature", "Malicious calculator input is refused")
def test_bad(): pass


@given("a running MCP server")
def given_srv(state):
    state["srv"].handle({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}})


@when(parsers.parse('I initialize and call the calculator with "{expr}"'))
def when_ok(state, expr):
    state["resp"] = state["srv"].handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                         "params": {"name": "calculator", "arguments": {"expression": expr}}})


@when(parsers.parse('I call the calculator with "{expr}"'))
def when_bad(state, expr):
    state["resp"] = state["srv"].handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                         "params": {"name": "calculator", "arguments": {"expression": expr}}})


@then(parsers.parse("I receive the result {expected:d}"))
def then_result(state, expected):
    assert str(expected) in state["resp"]["result"]["content"][0]["text"]


@then("the tool reports an error instead of executing it")
def then_error(state):
    assert state["resp"]["result"]["isError"] is True
