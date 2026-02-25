#!/usr/bin/env python3
"""Configure Claude Code to use ASTROFORGE MCP server."""

import json
from pathlib import Path

CLAUDE_CONFIG = Path.home() / ".claude.json"
PROJECT_PATH = "/Users/kovachevich/DEV-25/ASTROFORGE-V2"

# MCP Server configuration
MCP_SERVER_CONFIG = {
    "astroforge-config": {
        "type": "stdio",
        "command": "poetry",
        "args": ["run", "python", "-m", "src_py.mcp_server.server"],
        "cwd": PROJECT_PATH,
    }
}


def main():
    """Update Claude config to add ASTROFORGE MCP server."""
    if not CLAUDE_CONFIG.exists():
        print(f"Error: Claude config not found at {CLAUDE_CONFIG}")
        return 1

    # Read existing config
    with open(CLAUDE_CONFIG) as f:
        config = json.load(f)

    # Find the project config
    if "projects" not in config:
        print("Error: 'projects' key not found in Claude config")
        return 1

    if PROJECT_PATH not in config["projects"]:
        print(f"Error: Project path {PROJECT_PATH} not found in Claude config")
        return 1

    # Update MCP servers for this project
    project_config = config["projects"][PROJECT_PATH]
    if "mcpServers" not in project_config:
        project_config["mcpServers"] = {}

    # Add our MCP server
    project_config["mcpServers"].update(MCP_SERVER_CONFIG)

    # Write updated config
    with open(CLAUDE_CONFIG, "w") as f:
        json.dump(config, f, indent=2)

    print("✅ Successfully configured ASTROFORGE MCP server in Claude Code")
    print("   Server name: astroforge-config")
    print("   Command: poetry run python -m src_py.mcp_server.server")
    print(f"   Working directory: {PROJECT_PATH}")
    print("\n🔄 Restart Claude Code to activate the MCP server.")

    return 0


if __name__ == "__main__":
    exit(main())
