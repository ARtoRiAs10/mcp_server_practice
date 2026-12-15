Feature: MCP server practice
  As an MCP client
  I want to handshake and call tools over stdio
  So that any MCP host can use these tools

  Scenario: Successful handshake and tool call
    Given a running MCP server
    When I initialize and call the calculator with "6*7"
    Then I receive the result 42

  Scenario: Malicious calculator input is refused
    Given a running MCP server
    When I call the calculator with "__import__('os')"
    Then the tool reports an error instead of executing it
