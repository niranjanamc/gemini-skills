#!/usr/bin/env python3
"""
sync-my-skills.py
=================
Synchronizes custom skills and MCP servers from the version-controlled
`gemini-skills` repository into Antigravity's designated configuration
directory (~/.gemini/config/plugins/gemini-skills/) for both IDE and CLI.

Features:
- Pulls latest updates from remote GitHub repository (optional / default).
- Validates skill structure and YAML frontmatter (name, description).
- Expands path tokens (${REPO_ROOT}) in mcp_config.json to absolute host paths.
- Copies files (no symlinks) to ensure safe, isolated development.
- Updates ~/.gemini/config/skills.json for universal discovery.
- Queries Antigravity Language Server RPC to verify live detection.

Usage:
    python3 scripts/sync-my-skills.py [--pull | --no-pull] [--dry-run] [--list] [--verify]
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import urllib.error

# Resolve repository root regardless of current working directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)

GEMINI_CONFIG_DIR = os.path.expanduser("~/.gemini/config")
TARGET_PLUGIN_DIR = os.path.join(GEMINI_CONFIG_DIR, "plugins", "gemini-skills")
GLOBAL_SKILLS_JSON = os.path.join(GEMINI_CONFIG_DIR, "skills.json")

def print_step(title):
    print(f"\n\033[1;34m==>\033[0m \033[1m{title}\033[0m")

def print_ok(msg):
    print(f"  \033[32m✓\033[0m {msg}")

def print_warn(msg):
    print(f"  \033[33m⚠\033[0m {msg}")

def print_err(msg):
    print(f"  \033[31m✖\033[0m {msg}")

def print_info(msg):
    print(f"  \033[36m➜\033[0m {msg}")

def git_pull_updates():
    """Fetches and rebases the latest commits from the remote repository."""
    print_step("Checking Remote Repository Updates (Git)")
    try:
        # Check if remote exists
        remotes = subprocess.check_output(
            ["git", "-C", REPO_ROOT, "remote"], text=True
        ).strip().splitlines()

        if not remotes:
            print_warn("No git remotes configured; skipping pull.")
            return

        # Get active branch
        branch = subprocess.check_output(
            ["git", "-C", REPO_ROOT, "branch", "--show-current"], text=True
        ).strip()
        if not branch:
            branch = "main"

        print_info(f"Active branch: '{branch}'. Pulling latest changes from origin...")
        result = subprocess.run(
            ["git", "-C", REPO_ROOT, "pull", "--rebase", "origin", branch],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            stdout_clean = result.stdout.strip()
            if "Already up to date" in stdout_clean:
                print_ok("Repository is already up to date.")
            else:
                print_ok(f"Updated successfully:\n{stdout_clean}")
        else:
            print_warn(f"git pull returned non-zero ({result.returncode}):\n{result.stderr.strip()}")
            print_info("Continuing with local repository files...")
    except Exception as e:
        print_warn(f"Could not execute git pull: {e}. Continuing with local repository files...")

def parse_skill_frontmatter(skill_md_path):
    """Extracts YAML frontmatter (name, description) from SKILL.md."""
    if not os.path.isfile(skill_md_path):
        return None, "SKILL.md not found"

    try:
        with open(skill_md_path, "r", encoding="utf-8") as f:
            content = f.read()

        match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
        if not match:
            return None, "No YAML frontmatter (--- ... ---) detected"

        frontmatter_text = match.group(1)
        name_match = re.search(r"^name:\s*(.+)$", frontmatter_text, re.MULTILINE)
        desc_match = re.search(r"^description:\s*(?:>-|>)?\s*(.*?)(?=\n\w+:|$)", frontmatter_text, re.DOTALL | re.MULTILINE)

        name = name_match.group(1).strip() if name_match else None
        description = desc_match.group(1).strip().replace("\n", " ") if desc_match else None

        if not name or not description:
            return None, "Missing 'name' or 'description' in frontmatter"

        return {"name": name, "description": description}, None
    except Exception as e:
        return None, str(e)

def discover_and_validate_skills(skills_dir):
    """Scans and validates all skills in the skills directory."""
    skills = []
    if not os.path.isdir(skills_dir):
        return skills

    for item in sorted(os.listdir(skills_dir)):
        item_path = os.path.join(skills_dir, item)
        if os.path.isdir(item_path) and not item.startswith("."):
            skill_md = os.path.join(item_path, "SKILL.md")
            meta, err = parse_skill_frontmatter(skill_md)
            has_references = os.path.isdir(os.path.join(item_path, "references"))
            has_scripts = os.path.isdir(os.path.join(item_path, "scripts"))
            skills.append({
                "dir_name": item,
                "path": item_path,
                "meta": meta,
                "error": err,
                "has_references": has_references,
                "has_scripts": has_scripts
            })
    return skills

def discover_mcp_servers(repo_root):
    """Discovers MCP server configurations from config/mcp_config.json."""
    config_mcp = os.path.join(repo_root, "config", "mcp_config.json")
    if not os.path.isfile(config_mcp):
        return {}

    try:
        with open(config_mcp, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("mcpServers", {})
    except Exception as e:
        print_warn(f"Failed to read config/mcp_config.json: {e}")
        return {}

def build_resolved_mcp_config(repo_root):
    """Expands ${REPO_ROOT} in config/mcp_config.json into absolute paths."""
    config_mcp = os.path.join(repo_root, "config", "mcp_config.json")
    if not os.path.isfile(config_mcp):
        return {"mcpServers": {}}

    with open(config_mcp, "r", encoding="utf-8") as f:
        raw_text = f.read()

    # Expand ${REPO_ROOT}
    resolved_text = raw_text.replace("${REPO_ROOT}", repo_root)
    try:
        return json.loads(resolved_text)
    except Exception as e:
        print_err(f"JSON syntax error in resolved mcp_config.json: {e}")
        return {"mcpServers": {}}

def sync_skills_and_configs(repo_root, dry_run=False):
    """Copies skills and configuration files into Antigravity's designated plugin directory."""
    print_step("Deploying Custom Skills & MCP Servers to Antigravity (Copy Mode)")

    skills_src = os.path.join(repo_root, "skills")
    config_plugin_src = os.path.join(repo_root, "config", "plugin.json")
    skills = discover_and_validate_skills(skills_src)

    print_info(f"Target Antigravity Directory: {TARGET_PLUGIN_DIR}")

    if dry_run:
        print_warn("DRY RUN: No filesystem modifications will be made.")
        return skills

    # Ensure parent directory exists
    os.makedirs(os.path.dirname(TARGET_PLUGIN_DIR), exist_ok=True)

    # 1. Handle Plugin Manifest (plugin.json)
    dest_plugin_json = os.path.join(TARGET_PLUGIN_DIR, "plugin.json")
    os.makedirs(TARGET_PLUGIN_DIR, exist_ok=True)

    if os.path.isfile(config_plugin_src):
        shutil.copy2(config_plugin_src, dest_plugin_json)
        print_ok("Copied plugin manifest -> plugin.json")
    else:
        # Fallback default manifest
        default_manifest = {
            "name": "gemini-skills",
            "displayName": "Gemini Custom Skills & MCP Tools",
            "version": "1.0.0",
            "description": "Custom skills and MCP servers repository"
        }
        with open(dest_plugin_json, "w", encoding="utf-8") as f:
            json.dump(default_manifest, f, indent=2)
        print_ok("Created default plugin.json manifest")

    # 2. Handle MCP Configuration (mcp_config.json)
    resolved_mcp = build_resolved_mcp_config(repo_root)
    dest_mcp_json = os.path.join(TARGET_PLUGIN_DIR, "mcp_config.json")
    with open(dest_mcp_json, "w", encoding="utf-8") as f:
        json.dump(resolved_mcp, f, indent=2)
    mcp_count = len(resolved_mcp.get("mcpServers", {}))
    print_ok(f"Deployed mcp_config.json ({mcp_count} MCP server(s) configured)")

    # 3. Handle Skills Directory (skills/)
    dest_skills_dir = os.path.join(TARGET_PLUGIN_DIR, "skills")
    os.makedirs(dest_skills_dir, exist_ok=True)

    # Synchronize skills: remove old ones not in repo, copy current ones
    current_skill_dirs = {s["dir_name"] for s in skills if not s["error"]}

    # Clean removed skills in target
    for existing in os.listdir(dest_skills_dir):
        existing_path = os.path.join(dest_skills_dir, existing)
        if os.path.isdir(existing_path) and existing not in current_skill_dirs:
            shutil.rmtree(existing_path)
            print_warn(f"Removed deprecated skill from target: {existing}")

    # Copy active skills
    for s in skills:
        if s["error"]:
            print_err(f"Skipping invalid skill '{s['dir_name']}': {s['error']}")
            continue

        target_skill_path = os.path.join(dest_skills_dir, s["dir_name"])
        if os.path.exists(target_skill_path):
            shutil.rmtree(target_skill_path)

        shutil.copytree(s["path"], target_skill_path)
        features = []
        if s["has_references"]:
            features.append("references")
        if s["has_scripts"]:
            features.append("scripts")
        feat_str = f" [{', '.join(features)}]" if features else ""
        print_ok(f"Synchronized skill: '{s['meta']['name']}'{feat_str}")

    # 4. Update ~/.gemini/config/skills.json for universal fallback discovery
    update_skills_json(dest_skills_dir)

    return skills

def update_skills_json(dest_skills_dir):
    """Ensures ~/.gemini/config/skills.json registers the custom skills directory."""
    try:
        skills_json_data = {"entries": []}
        if os.path.isfile(GLOBAL_SKILLS_JSON):
            try:
                with open(GLOBAL_SKILLS_JSON, "r", encoding="utf-8") as f:
                    skills_json_data = json.load(f)
            except Exception:
                skills_json_data = {"entries": []}

        entries = skills_json_data.get("entries", [])
        entry_paths = [e.get("path") for e in entries if isinstance(e, dict)]

        if dest_skills_dir not in entry_paths:
            entries.append({"path": dest_skills_dir})
            skills_json_data["entries"] = entries
            with open(GLOBAL_SKILLS_JSON, "w", encoding="utf-8") as f:
                json.dump(skills_json_data, f, indent=2)
            print_ok("Registered skills directory in ~/.gemini/config/skills.json")
        else:
            print_ok("~/.gemini/config/skills.json entry already present")
    except Exception as e:
        print_warn(f"Could not update skills.json: {e}")

def verify_with_language_server():
    """Queries the local Antigravity Language Server RPC to verify active detection."""
    print_step("Verifying with Antigravity Language Server")
    ls_address = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "localhost:5387")
    csrf_token = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")

    url = f"http://{ls_address}/exa.language_server_pb.LanguageServerService/GetAllPlugins"
    headers = {
        "Content-Type": "application/json",
        "x-codeium-csrf-token": csrf_token
    }

    try:
        req = urllib.request.Request(url, data=b"{}", headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            plugins = data.get("plugins", [])

            custom_plugin = None
            for p in plugins:
                name = p.get("name")
                dir_name = p.get("path", "").split("/")[-1]
                if name == "gemini-skills" or dir_name == "gemini-skills":
                    custom_plugin = p
                    break

            if custom_plugin:
                print_ok("Language Server detected 'gemini-skills' plugin successfully!")
                skills_list = [s.get("name") for s in custom_plugin.get("skills", [])]
                mcp_list = [m.get("serverName") for m in custom_plugin.get("mcpServers", [])]
                print_info(f"Active Skills in LS: {skills_list}")
                if mcp_list:
                    print_info(f"Active MCP Servers in LS: {mcp_list}")
            else:
                print_warn("Plugin files deployed, but 'gemini-skills' was not yet returned in GetAllPlugins RPC.")
                print_info("Antigravity will dynamically detect it upon the next workspace interaction or restart.")
    except urllib.error.URLError as e:
        print_warn(f"Language Server not reachable at {ls_address} ({e.reason}).")
        print_info("Files are properly deployed. Antigravity IDE/CLI will read them upon launch.")
    except Exception as e:
        print_warn(f"RPC check skipped: {e}")

def list_inventory(repo_root):
    """Prints a structured summary of all skills and MCP servers in the repo."""
    print_step("Repository Customization Inventory")
    skills = discover_and_validate_skills(os.path.join(repo_root, "skills"))
    mcp_servers = discover_mcp_servers(repo_root)

    print(f"\n\033[1mSkills ({len(skills)} found):\033[0m")
    for s in skills:
        if s["error"]:
            print(f"  \033[31m✖ {s['dir_name']}\033[0m — ERROR: {s['error']}")
        else:
            name = s["meta"]["name"]
            desc = s["meta"]["description"][:80] + ("..." if len(s["meta"]["description"]) > 80 else "")
            feat = []
            if s["has_references"]:
                feat.append("references")
            if s["has_scripts"]:
                feat.append("scripts")
            feat_tag = f" \033[35m[{', '.join(feat)}]\033[0m" if feat else ""
            print(f"  \033[32m✓\033[0m \033[1m{name}\033[0m{feat_tag}: {desc}")

    print(f"\n\033[1mMCP Servers ({len(mcp_servers)} configured):\033[0m")
    for name, conf in mcp_servers.items():
        cmd = conf.get("command", "")
        args = " ".join(conf.get("args", []))
        print(f"  \033[32m✓\033[0m \033[1m{name}\033[0m: `{cmd} {args}`")

def main():
    parser = argparse.ArgumentParser(description="Synchronize gemini-skills into Antigravity IDE and CLI.")
    parser.add_argument("--pull", action="store_true", default=True, help="Pull latest git updates from remote (default: True)")
    parser.add_argument("--no-pull", dest="pull", action="store_false", help="Skip pulling from git remote")
    parser.add_argument("--dry-run", action="store_true", help="Simulate execution without modifying files")
    parser.add_argument("--list", action="store_true", help="List all skills and MCP servers in the repository and exit")
    parser.add_argument("--verify", action="store_true", help="Check Language Server detection and exit")

    args = parser.parse_args()

    print("\033[1;36m=====================================================\033[0m")
    print("\033[1;36m  Gemini / Antigravity Custom Skills & MCP Sync Engine\033[0m")
    print(f"\033[1;36m  Repository: {REPO_ROOT}\033[0m")
    print("\033[1;36m=====================================================\033[0m")

    if args.list:
        list_inventory(REPO_ROOT)
        return

    if args.verify:
        verify_with_language_server()
        return

    # Step 1: Git Pull Updates (if enabled)
    if args.pull:
        git_pull_updates()

    # Step 2: Sync Skills and Configs via Copy Mode
    sync_skills_and_configs(REPO_ROOT, dry_run=args.dry_run)

    # Step 3: Verify with Language Server
    if not args.dry_run:
        verify_with_language_server()

    print("\n\033[32m✔ Synchronization complete!\033[0m Your custom skills and MCP tools are ready for use in Antigravity IDE & CLI.\n")

if __name__ == "__main__":
    main()
