"""
Codex MCP Server - 单一工具，让 Claude Code 把问题/代码直接发给 Codex
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("codex-mcp-server")

CODEX_BIN = shutil.which("codex") or "codex"
HOME_DIR = Path.home()
CODEX_DIR = HOME_DIR / ".codex"


def _get_codex_env() -> dict[str, str]:
    env = dict(os.environ)
    env["HOME"] = str(HOME_DIR)
    env["USERPROFILE"] = str(HOME_DIR)
    auth_path = CODEX_DIR / "auth.json"
    if auth_path.exists() and not env.get("OPENAI_API_KEY"):
        try:
            with open(auth_path, encoding="utf-8") as f:
                auth = json.load(f)
            if "OPENAI_API_KEY" in auth:
                env["OPENAI_API_KEY"] = auth["OPENAI_API_KEY"]
        except Exception:
            pass
    return env


@mcp.tool()
def codex(prompt: str, model: str | None = None, working_dir: str | None = None) -> str:
    """Call local Codex CLI with a prompt. Use this to ask Codex to debug, review, or fix code.
    Pass the actual code/question content directly in the prompt - do NOT ask Codex to read files.

    Args:
        prompt: The question, code, or task to send to Codex
        model: Model override (e.g. 'o3', 'o4-mini'). Defaults to Codex's config.
        working_dir: Working directory for Codex
    """
    cmd = [
        CODEX_BIN, "exec",
        "--json",
        "--skip-git-repo-check",
        "--dangerously-bypass-approvals-and-sandbox",
        "-",
    ]
    if model:
        cmd += ["-m", model]
    if working_dir:
        cmd += ["-C", working_dir]

    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=120,
            encoding="utf-8", errors="replace",
            env=_get_codex_env(),
            input=prompt,
        )
    except subprocess.TimeoutExpired:
        return "Codex timed out after 120s"
    except Exception as e:
        return f"Subprocess error: {e}"

    messages = []
    for line in proc.stdout.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
            if event.get("type") == "item.completed":
                item = event.get("item", {})
                if item.get("type") == "agent_message":
                    text = item.get("text", "")
                    if text:
                        messages.append(text)
        except json.JSONDecodeError:
            pass

    if messages:
        return "\n".join(messages)
    if proc.returncode != 0:
        return f"Codex error (exit {proc.returncode}): {proc.stderr[-500:]}"
    return proc.stdout[-500:] if proc.stdout else "No output"


if __name__ == "__main__":
    mcp.run(transport="stdio")
