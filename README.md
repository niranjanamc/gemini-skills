# gemini-skills

> Centralized repository for custom **Google Antigravity** & **Gemini CLI** skills and Model Context Protocol (MCP) servers.

This repository allows you to author, test, and version-control your custom skills and MCP servers in one place, then sync them into Antigravity's designated configuration directory for immediate use in both **Antigravity IDE** and **Antigravity CLI (`agy`)**.

---

## Quick Start

To pull the latest changes from GitHub and deploy your skills and MCP tools into Antigravity:

```bash
# From repository root
python3 scripts/sync-my-skills.py
```

Optional CLI flags:
```bash
python3 scripts/sync-my-skills.py --list      # Display all skills & MCP servers in the repo
python3 scripts/sync-my-skills.py --no-pull  # Deploy local files without pulling from git
python3 scripts/sync-my-skills.py --dry-run  # Simulate execution without writing files
python3 scripts/sync-my-skills.py --verify   # Check Language Server recognition status
```

---

## Directory Structure

```text
gemini-skills/
├── README.md                           # Documentation and guides
├── scripts/                            # Management and synchronization scripts
│   └── sync-my-skills.py               # Master sync engine (zero dependencies)
├── config/                             # Antigravity configurations
│   ├── plugin.json                     # Antigravity Plugin manifest
│   └── mcp_config.json                 # Declarative MCP server definitions
├── skills/                             # Custom skills catalog
│   ├── prompt-architect/               # Level 1 prompt engineering skill
│   │   └── SKILL.md                    # 7-phase workflow & 12-point audit
│   └── security-scan/                  # Level 2 modular security scan skill
│       ├── SKILL.md                    # Core router & rules
│       └── references/                 # Domain-specific rulebooks
│           ├── 01-owasp-web-api-rules.md
│           ├── 02-static-frontend-rules.md
│           ├── 03-supabase-database-rules.md
│           ├── 04-infra-cloud-ddos-rules.md
│           └── 05-pii-dpdp-gdpr-compliance.md
├── mcp-servers/                        # Custom MCP servers catalog
│   ├── README.md                       # MCP development guide
│   └── template-server/                # Reference stdio MCP server
│       ├── server.py
│       └── requirements.txt
└── .agents/
    └── skills.json                     # Workspace discovery registration
```

---

## Active Catalog

### 1. Skills

| Skill | Type | Description |
| :--- | :--- | :--- |
| **`prompt-architect`** | Level 1 (Single-file) | Transforms raw requests into model-agnostic, production-grade `.prompt.md` files via a 7-phase workflow and 12-point verification audit. |
| **`security-scan`** | Level 2 (Modular) | White-box adversarial security & PII compliance review of web apps, APIs, Supabase, and cloud configs (OWASP Top 10, Supabase RLS, DDoS resilience, DPDP Act / GDPR). |

### 2. MCP Servers

| Server | Transport | Description |
| :--- | :--- | :--- |
| **`template-server`** | Stdio (Python) | Built-in reference MCP stdio server providing sample health check / ping tool. |

---

## How It Works (Antigravity Architecture)

1. **Progressive Disclosure**: Antigravity indexes the `name` and `description` of each skill into the model's system prompt. Detailed instructions and reference rulebooks are loaded on-demand only when a task matches the trigger conditions.
2. **Isolated Copy Mode**: The sync script copies files from `gemini-skills` to `~/.gemini/config/plugins/gemini-skills/`. This ensures local git development and branching do not disrupt your live agent environment until you explicitly run the sync script.
3. **Dynamic Path Resolution**: Any `${REPO_ROOT}` placeholder in `config/mcp_config.json` is automatically expanded to the absolute path of this repository when deployed.
4. **Unified Language Server**: Antigravity IDE and Antigravity CLI share the same Language Server. When `sync-my-skills.py` runs, changes are automatically ingested across both surfaces.

---

## Adding a New Skill

Create a new directory under `skills/<skill-name>/`:

```bash
mkdir -p skills/my-new-skill
```

Add a `SKILL.md` with required YAML frontmatter:

```markdown
---
name: my-new-skill
description: Describe when the agent should use this skill in third-person.
---

# My New Skill Title

Step-by-step instructions for the agent...
```

For advanced skills:
- **`references/`**: Place specialized documentation or checklists here to keep `SKILL.md` lightweight.
- **`scripts/`**: Include executable helper scripts for deterministic automation.
- **`resources/`**: Store code templates, schemas, and assets.

Run `python3 scripts/sync-my-skills.py` to deploy the new skill.

---

## Adding a Custom MCP Server

1. Create a directory under `mcp-servers/<server-name>/`.
2. Add your server script (Python, Node.js, Go, or shell).
3. Register the server in `config/mcp_config.json`:

```json
{
  "mcpServers": {
    "my-server": {
      "command": "python3",
      "args": [
        "${REPO_ROOT}/mcp-servers/my-server/server.py"
      ]
    }
  }
}
```

4. Run `python3 scripts/sync-my-skills.py` to stage and verify the MCP tools.
