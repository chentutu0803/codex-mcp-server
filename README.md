# Codex MCP Server

A lightweight MCP (Model Context Protocol) server that bridges [Claude Code](https://docs.anthropic.com/en/docs/claude-code) with your local [Codex CLI](https://github.com/openai/codex), letting Claude Code delegate debugging and code review tasks to Codex.

## Why?

Claude Code is great at writing code. Codex has strong debugging capabilities. This MCP server lets them work together - Claude Code writes code, then calls Codex to debug it.

## How it works

```
Claude Code  →  MCP tool call  →  Codex CLI  →  response back to Claude Code
```

Claude Code passes the code/question directly in the prompt (no file I/O from Codex side), gets Codex's analysis back, and can iterate.

## Prerequisites

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) installed
- [Codex CLI](https://github.com/openai/codex) installed and authenticated (`codex login`)
- Python 3.10+
- `mcp` Python package (`pip install "mcp>=1.0.0"`)

## Install

### Option 1: Clone and configure

```bash
git clone https://github.com/chentutu0803/codex-mcp-server.git
cd codex-mcp-server
pip install -r requirements.txt
```

Then add to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "codex": {
      "command": "python",
      "args": ["/path/to/codex-mcp-server/server.py"]
    }
  }
}
```

### Option 2: Claude Code CLI

```bash
claude mcp add codex -- python /path/to/codex-mcp-server/server.py
```

## Usage

Once configured, restart Claude Code. You can now say things like:

> "Use codex to check if this function has any bugs: def divide(a, b): return a / b"

Claude Code will call the `codex` MCP tool, passing your code/question to Codex CLI, and return the response.

### Multi-turn debugging

Claude Code can call `codex` multiple times in sequence:

1. "Write a function that sorts a list"
2. "Ask codex to debug the code you just wrote"
3. If Codex finds issues, Claude Code can fix them and ask Codex again

## Tool Reference

### `codex`

| Parameter   | Type   | Required | Description                                          |
|-------------|--------|----------|------------------------------------------------------|
| `prompt`    | string | Yes      | The question, code, or task to send to Codex         |
| `model`     | string | No       | Model override (e.g. `o3`, `o4-mini`)                |
| `working_dir` | string | No     | Working directory for Codex                           |

## Security Notes

- No API keys are stored in the code. Codex credentials are read from `~/.codex/auth.json`.
- The server uses `--dangerously-bypass-approvals-and-sandbox` to avoid Windows sandbox issues. Only use in trusted environments.
- `--skip-git-repo-check` is set so Codex can run outside git repositories.

## License

MIT
