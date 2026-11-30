# Custom MCP Servers

This directory contains custom **Model Context Protocol (MCP)** servers developed for Antigravity IDE and Antigravity CLI.

---

## Directory Structure

Each custom server lives in its own subdirectory:

```text
mcp-servers/
├── README.md
├── template-server/               # Built-in reference MCP server
│   ├── server.py
│   └── requirements.txt
└── <your-server-name>/            # Your custom MCP server
    ├── server.py / index.js
    ├── package.json / requirements.txt
    └── README.md
```

---

## How Custom MCP Servers Are Configured

1. Create a subdirectory for your server under `mcp-servers/<your-server-name>/`.
2. Register the server in `config/mcp_config.json` using the `${REPO_ROOT}` placeholder for portable absolute path resolution:

```json
{
  "mcpServers": {
    "my-custom-tool": {
      "command": "python3",
      "args": [
        "${REPO_ROOT}/mcp-servers/my-custom-tool/server.py"
      ],
      "env": {
        "CUSTOM_VAR": "value"
      }
    }
  }
}
```

3. Run `./scripts/sync-my-skills.py`. The sync script will:
   - Resolve `${REPO_ROOT}` to your machine's absolute path.
   - Stage the server configuration into the Antigravity plugin manifest.
   - Verify that the Antigravity Language Server detects the server.
