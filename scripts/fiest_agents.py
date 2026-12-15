#!/usr/bin/env python3
"""Validate the Fiest plugins and package them for OpenAI and Antigravity.

Each plugin under plugins/ is one self-contained folder: what Claude Code,
Cursor and Codex install as it is, and what the OpenAI and Antigravity
packages are built from. The two marketplace files at the root list them.

    python3 scripts/fiest_agents.py prepare-directory
    python3 scripts/fiest_agents.py validate
    python3 scripts/fiest_agents.py package-openai --output dist/review
    python3 scripts/fiest_agents.py package-antigravity --output dist/agy \
        [--base-url https://github.com/Fiest-Oy/fiest-agents/releases/download/<tag>]

Standard library only. Nothing here uploads, publishes or needs credentials.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The one MCP endpoint each plugin may point at. Anything else, or any header,
# command or environment override, is refused.
ENDPOINTS = {
    "fiest-business": "https://mcp.fiest.io/mcp",
    "fiest": "https://app-mcp.fiest.io/mcp",
}
# The OpenAI packages keep the internal names they were prepared under: the
# live Fiest Business listing was uploaded as `fiest`, and its MCP mapping
# must stay the same. Users see the display names.
OPENAI_NAMES = {"fiest-business": "fiest", "fiest": "fiest-app"}
# Claude's directory rejected fiest-app. Keep the existing install name in
# Cursor and Antigravity and the same source folders for every provider.
PLUGIN_NAMES = {"fiest-business": "fiest-business", "fiest": "fiest-app"}
CLAUDE_NAMES = {**PLUGIN_NAMES, "fiest": "dine-with-fiest"}
# Antigravity calls a plugin's tool mcp_<plugin>_<server>_<tool> and drops a
# tool whose full name is over 64 characters. Under the server name
# fiest-business it dropped nine Business tools (1 December 2026), so its
# server is fiest. The longest Business tool name is 36 characters; the prefix
# must leave room for at least ANTIGRAVITY_TOOL_NAME_ROOM.
ANTIGRAVITY_NAMES = {"fiest-business": "fiest", "fiest": "fiest"}
ANTIGRAVITY_TOOL_NAME_LIMIT = 64
ANTIGRAVITY_TOOL_NAME_ROOM = 39
OPENAI_OAUTH_BASE = {
    "fiest": "https://app-api.fiest.io/oauth/oauth2",
    "fiest-business": "https://auth.fiest.io/api/auth/oauth2",
}
# What each OpenAI package always asks for. The default scopes are checked
# against Fiest Services' reviewed list by its skill sync.
OPENAI_BASE_SCOPES = {
    "fiest-business": ["openid", "offline_access"],
    "fiest": ["offline_access"],
}
# Plugins declare servers only in their MCP files, never inline in a manifest,
# and carry no hooks, commands or agents that would run or prompt on their own.
FORBIDDEN_MANIFEST_KEYS = {"mcpServers", "hooks", "commands", "agents", "lspServers"}
MARKETPLACES = (".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json")
FORBIDDEN_MCP_KEYS = {"headers", "env", "command", "args", "cwd"}
FORBIDDEN_NAMES = re.compile(r"(^\.env|\.pem$|\.key$|\.p12$|\.pfx$|^AGENTS\.md$|^CLAUDE\.md$)")
# Claude discovers one icon automatically. Extra images or references to
# image files in other plugin text disqualify even that icon (December 2026).
DIRECTORY_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml"}
CLAUDE_ICON = ".claude-plugin/icon.png"
IMAGE_REFERENCE = re.compile(r"\.(?:png|jpe?g|gif|webp|ico|svg|avif|bmp|tiff?)\b", re.I)
# Setup instructions belong in the repository README, outside the two submissions.
INSTALL_COMMAND = re.compile(
    r"(?im)^\s*(?:/plugin\s+(?:install|marketplace)|(?:codex|agy)\s+plugin\s+"
    r"(?:add|install|marketplace)|claude\s+--plugin-dir|(?:npm|npx|pnpm|bunx)\s+)"
)
PACKAGE_LOGOS = {"fiest": "assets/fiest.png", "fiest-business": "assets/fiest-restaurants.png"}
DISPLAY_NAMES = {"fiest": "Fiest", "fiest-business": "Fiest Business"}
VERSION = re.compile(r"^\d+\.\d+\.\d+$")


class Invalid(Exception):
    pass


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Invalid(f"missing {path.relative_to(ROOT)}") from None
    except json.JSONDecodeError as error:
        raise Invalid(f"{path.relative_to(ROOT)} is not valid JSON: {error}") from None


def walk(directory: Path, prefix: str = "") -> list[str]:
    """Files in the order fiest-services' skill sync hashes them."""
    out: list[str] = []
    for entry in sorted(p.name for p in directory.iterdir()):
        path = directory / entry
        if path.is_symlink():
            raise Invalid(f"symlinks are not allowed: {path.relative_to(ROOT)}")
        if path.is_dir():
            out.extend(walk(path, f"{prefix}{entry}/"))
        else:
            out.append(f"{prefix}{entry}")
    return out


def skill_fingerprint(skill_dir: Path) -> tuple[dict[str, str], str]:
    hashes = {
        name: hashlib.sha256((skill_dir / name).read_bytes()).hexdigest()
        for name in walk(skill_dir)
    }
    joined = "".join(f"{name}\0{digest}\n" for name, digest in hashes.items())
    return hashes, hashlib.sha256(joined.encode()).hexdigest()


def frontmatter(text: str, where: str) -> str:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise Invalid(f"{where} needs YAML frontmatter")
    return match.group(1)


def check_mcp(config: dict, plugin: str, where: str, *, openai: bool = False, antigravity: bool = False) -> None:
    servers = config.get("mcpServers")
    if not isinstance(servers, dict) or len(servers) != 1:
        raise Invalid(f"{where} must define exactly one MCP server")
    (key, server), = servers.items()
    expected_key = OPENAI_NAMES[plugin] if openai else ANTIGRAVITY_NAMES[plugin] if antigravity else plugin
    if key != expected_key:
        raise Invalid(f"{where}: server is named {key!r}, expected {expected_key!r}")
    room = ANTIGRAVITY_TOOL_NAME_LIMIT - len(f"mcp_{plugin}_{key}_")
    if antigravity and room < ANTIGRAVITY_TOOL_NAME_ROOM:
        raise Invalid(f"{where}: Antigravity would leave {room} characters for tool names, needs {ANTIGRAVITY_TOOL_NAME_ROOM}")
    # Antigravity's mcp_config.json names a remote server's address serverUrl.
    url_key = "serverUrl" if antigravity else "url"
    if server.get(url_key) != ENDPOINTS[plugin]:
        raise Invalid(f"{where}: {url_key} must be {ENDPOINTS[plugin]}")
    if antigravity and set(server) != {"serverUrl"}:
        raise Invalid(f"{where}: only serverUrl is allowed")
    if FORBIDDEN_MCP_KEYS & set(server):
        raise Invalid(f"{where}: {sorted(FORBIDDEN_MCP_KEYS & set(server))} are not allowed")
    if openai:
        auth = server.get("extensions", {}).get("com.openai", {}).get("auth", {})
        base, default = auth.get("baseScopes"), auth.get("defaultScopes")
        if server.get("type") != "streamable-http" or auth.get("type") != "oauth":
            raise Invalid(f"{where}: must be streamable-http with OAuth")
        issuer = OPENAI_OAUTH_BASE[plugin]
        expected = {
            "authorizationUrl": f"{issuer}/authorize",
            "tokenUrl": f"{issuer}/token",
            "registrationUrl": f"{issuer}/register",
            "client": {"mode": "dcr"},
        }
        for field, value in expected.items():
            if auth.get(field) != value:
                raise Invalid(f"{where}: {field} must match the reviewed OAuth configuration")
        if set(auth) - {"type", "baseScopes", "defaultScopes"} - set(expected):
            raise Invalid(f"{where}: unexpected OAuth fields")
        if base != OPENAI_BASE_SCOPES[plugin]:
            raise Invalid(f"{where}: baseScopes must be {OPENAI_BASE_SCOPES[plugin]}")
        if not isinstance(default, list) or not set(base) <= set(default):
            raise Invalid(f"{where}: defaultScopes must include the baseScopes")


def check_rules(root: Path, name: str) -> None:
    """One Markdown file per rule, read by both Cursor (a plugin's rules/ takes
    .md; description and alwaysApply) and Antigravity (trigger). Claude's
    directory refuses Cursor's .mdc files, so there is no second copy."""
    rules_dir = root / "rules"
    rules = sorted(rules_dir.iterdir()) if rules_dir.is_dir() else []
    for rule in rules:
        where = f"plugins/{name}/rules/{rule.name}"
        if rule.suffix != ".md":
            raise Invalid(f"{where}: a rule is one .md file that Cursor and Antigravity both read")
        head = frontmatter(rule.read_text(encoding="utf-8"), where)
        if not re.search(r"^description: \S", head, re.M):
            raise Invalid(f"{where} needs a description")
        if not re.search(r"^alwaysApply: true$", head, re.M):
            raise Invalid(f"{where} must say alwaysApply: true for Cursor")
        if not re.search(r"^trigger: always_on$", head, re.M):
            raise Invalid(f"{where} must say trigger: always_on for Antigravity")


def check_antigravity(root: Path, name: str, claude: dict) -> None:
    """Antigravity (Google's agent, with Gemini) reads the packaged
    plugin.json, mcp_config.json and rules/*.md. They must say what the
    Claude manifest says."""
    where = f"providers/antigravity/{name}/plugin.json"
    manifest = load_json(ROOT / where)
    if manifest.get("name") != PLUGIN_NAMES[name]:
        raise Invalid(f"{where}: expected install name {PLUGIN_NAMES[name]}")
    for key in ("version", "description", "displayName"):
        if manifest.get(key) != claude.get(key):
            raise Invalid(f"{where}: {key} differs from the Claude manifest")
    if FORBIDDEN_MANIFEST_KEYS & set(manifest):
        raise Invalid(f"{where} declares {sorted(FORBIDDEN_MANIFEST_KEYS & set(manifest))}: keep servers in mcp_config.json")
    logo = manifest.get("logo", "")
    if logo != PACKAGE_LOGOS[name]:
        raise Invalid(f"{where}: logo {logo!r} must be {PACKAGE_LOGOS[name]}")
    prompts = manifest.get("suggestedPrompts")
    if not isinstance(prompts, list) or not 1 <= len(prompts) <= 5 or not all(isinstance(p, str) and p.strip() for p in prompts):
        raise Invalid(f"{where}: suggestedPrompts must be one to five prompts")
    check_mcp(load_json(root / "mcp_config.json"), name, f"plugins/{name}/mcp_config.json", antigravity=True)


def validate_plugin(name: str) -> dict:
    root = ROOT / "plugins" / name
    if name not in ENDPOINTS:
        raise Invalid(f"plugins/{name} has no reviewed endpoint in ENDPOINTS")
    if root.is_symlink():
        raise Invalid(f"symlinks are not allowed: plugins/{name}")
    files = walk(root)
    if any(file.startswith("openai/") for file in files):
        raise Invalid(f"plugins/{name}: keep OpenAI manifests in providers/openai/{name}")
    for file in files:
        # Every part of the path, so a folder named .env is caught too.
        if any(FORBIDDEN_NAMES.search(part) for part in file.split("/")):
            raise Invalid(f"plugins/{name}/{file} must not be published")
        if file == CLAUDE_ICON:
            continue
        if Path(file).suffix.lower() not in DIRECTORY_SUFFIXES:
            raise Invalid(f"plugins/{name}/{file}: Claude's plugin directory accepts only text files and the listing icon here")
        try:
            content = (root / file).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise Invalid(f"plugins/{name}/{file}: expected UTF-8 text") from None
        if INSTALL_COMMAND.search(content):
            raise Invalid(f"plugins/{name}/{file}: keep installation commands in the repository README")
        if IMAGE_REFERENCE.search(content):
            raise Invalid(f"plugins/{name}/{file}: image reference conflicts with Claude's icon policy")
    if CLAUDE_ICON not in files or not (root / CLAUDE_ICON).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        raise Invalid(f"plugins/{name}: missing or invalid {CLAUDE_ICON}")

    claude = load_json(root / ".claude-plugin/plugin.json")
    cursor = load_json(root / ".cursor-plugin/plugin.json")
    openai_root = ROOT / "providers" / "openai" / name
    openai_plugin = load_json(openai_root / "plugin.json")
    for label, manifest, names in (("Claude", claude, CLAUDE_NAMES), ("Cursor", cursor, PLUGIN_NAMES)):
        if manifest.get("name") != names[name]:
            raise Invalid(f"{label} manifest of plugins/{name} is named {manifest.get('name')!r}, expected {names[name]!r}")
        if FORBIDDEN_MANIFEST_KEYS & set(manifest):
            raise Invalid(f"{label} manifest of plugins/{name} declares {sorted(FORBIDDEN_MANIFEST_KEYS & set(manifest))}: keep servers in the MCP files")
    version = claude.get("version", "")
    if not VERSION.match(version):
        raise Invalid(f"plugins/{name}: version {version!r} is not x.y.z")
    for label, manifest in (("Cursor", cursor), ("OpenAI", openai_plugin)):
        if manifest.get("version") != version:
            raise Invalid(f"plugins/{name}: {label} version {manifest.get('version')!r} differs from {version}")
    if cursor.get("description") != claude.get("description"):
        raise Invalid(f"plugins/{name}: Claude and Cursor descriptions differ")
    if cursor.get("displayName") != claude.get("displayName"):
        raise Invalid(f"plugins/{name}: Claude and Cursor display names differ")
    if openai_plugin.get("name") != OPENAI_NAMES[name]:
        raise Invalid(f"plugins/{name}: OpenAI package is named {openai_plugin.get('name')!r}")
    if claude.get("displayName") != DISPLAY_NAMES[name]:
        raise Invalid(f"plugins/{name}: expected display name {DISPLAY_NAMES[name]}")
    # Claude Code ignores these fields, but the directory uses all three.
    interface = openai_plugin["extensions"]["com.openai"]["interface"]
    for field in ("privacyPolicy", "support", "termsOfService"):
        url = claude.get(field + "Url")
        if not isinstance(url, str) or not url.startswith("https://fiest.io/") or url != interface.get(field + "URL"):
            raise Invalid(f"plugins/{name}: {field}Url must match the Fiest listing link in both providers")
    if "icon" in claude or "logo" in cursor:
        raise Invalid(f"plugins/{name}: let Claude discover the listing icon automatically")
    # Every file the OpenAI manifest names must be inside the package, which
    # carries assets/ and skills/ beside the manifests.
    for path in re.findall(r'"(\./[^"]+)"', json.dumps(openai_plugin)):
        if not path.startswith("./assets/"):
            raise Invalid(f"plugins/{name}: OpenAI file {path} must be in assets/")
        if path != "./" + PACKAGE_LOGOS[name]:
            raise Invalid(f"plugins/{name}: OpenAI artwork {path} is missing")

    check_mcp(load_json(root / ".mcp.json"), name, f"plugins/{name}/.mcp.json")
    check_mcp(load_json(root / "mcp.json"), name, f"plugins/{name}/mcp.json")
    openai_mcp = openai_root / "mcp.json"
    check_mcp(load_json(openai_mcp), name, str(openai_mcp.relative_to(ROOT)), openai=True)
    check_antigravity(root, name, claude)

    check_rules(root, name)

    skills_dir = root / "skills"
    skills = sorted(p.name for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    if len(skills) != 1:
        raise Invalid(f"plugins/{name} must carry exactly one skill, found {skills}")
    skill = skills[0]
    entry = (skills_dir / skill / "SKILL.md").read_text(encoding="utf-8")
    head = frontmatter(entry, f"plugins/{name}/skills/{skill}/SKILL.md")
    if not re.search(rf"^name: {re.escape(skill)}$", head, re.M):
        raise Invalid(f"plugins/{name}/skills/{skill}/SKILL.md must be named {skill}")
    if not re.search(r"^description: \S", head, re.M):
        raise Invalid(f"plugins/{name}/skills/{skill}/SKILL.md needs a description")
    skill_version = re.search(r'^ {2}version: "(\d+\.\d+\.\d+)"$', head, re.M)
    if not skill_version:
        raise Invalid(f"plugins/{name}/skills/{skill}/SKILL.md needs metadata.version")

    # The skill is edited in fiest-services and copied here by its sync; the
    # manifest records what was copied, so a hand edit here is caught.
    source = load_json(root / "skill-source.json")
    if "notice" in source:
        raise Invalid(f"plugins/{name}/skill-source.json: run prepare-directory after syncing skills")
    hashes, fingerprint = skill_fingerprint(skills_dir / skill)
    if source.get("skill") != skill or source.get("version") != skill_version.group(1):
        raise Invalid(f"plugins/{name}/skill-source.json names {source.get('skill')} {source.get('version')}, not {skill} {skill_version.group(1)}")
    if source.get("files") != hashes or source.get("fingerprint") != fingerprint:
        raise Invalid(f"plugins/{name}/skills/{skill} differs from its skill-source.json: edit it in fiest-services and run its sync")

    for required in ("README.md", "LICENSE.txt", "NOTICE.md"):
        if not (root / required).is_file():
            raise Invalid(f"plugins/{name}/{required} is missing")
    return {"name": name, "version": version, "skill": skill, "skillVersion": skill_version.group(1)}


def prepare_directory() -> None:
    """Drop the maintainer-only notice written by the Services skill sync."""
    for folder in PLUGIN_NAMES:
        path = ROOT / "plugins" / folder / "skill-source.json"
        if any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
            raise Invalid(f"symlinks are not allowed: {path}")
        source = load_json(path)
        if "notice" in source:
            del source["notice"]
            path.write_text(json.dumps(source, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate() -> list[dict]:
    if (ROOT / "plugins").is_symlink():
        raise Invalid("symlinks are not allowed: plugins")
    plugin_dirs = sorted(p.name for p in (ROOT / "plugins").iterdir() if p.is_dir() or p.is_symlink())
    normalized = []
    for marketplace, names in zip(MARKETPLACES, (CLAUDE_NAMES, PLUGIN_NAMES)):
        folders = {install: folder for folder, install in names.items()}
        data = load_json(ROOT / marketplace)
        if not isinstance(data.get("name"), str) or not data["name"]:
            raise Invalid(f"{marketplace} needs a name")
        if not isinstance(data.get("owner"), dict) or not data["owner"].get("name"):
            raise Invalid(f"{marketplace} needs an owner with a name")
        if not isinstance(data.get("plugins"), list):
            raise Invalid(f"{marketplace} needs a plugins list")
        listed = [entry.get("name") for entry in data.get("plugins", [])]
        expected = sorted(names.get(folder, folder) for folder in plugin_dirs)
        if sorted(listed) != expected:
            raise Invalid(f"{marketplace} lists {listed}, but plugins/ holds {expected}")
        entries = []
        for entry in data["plugins"]:
            folder = folders.get(entry["name"], entry["name"])
            if entry.get("source") != f"./plugins/{folder}":
                raise Invalid(f"{marketplace}: {entry['name']} must come from ./plugins/{folder}")
            entries.append({**entry, "name": folder})
        normalized.append(entries)
    if normalized[0] != normalized[1]:
        raise Invalid("The Claude and Cursor marketplaces list different plugins")
    results = [validate_plugin(name) for name in plugin_dirs]
    for entry in normalized[0]:
        manifest = load_json(ROOT / "plugins" / entry["name"] / ".claude-plugin/plugin.json")
        if entry.get("description") != manifest.get("description"):
            raise Invalid(f"marketplaces: {entry['name']}'s description differs from its plugin")
    return results


def package_assets_and_skills(root: Path) -> list[tuple[str, Path]]:
    """Both ZIP formats use the same icon bytes under their existing asset path."""
    skills = root / "skills"
    return [(PACKAGE_LOGOS[root.name], root / CLAUDE_ICON)] + [
        (f"skills/{name}", skills / name) for name in walk(skills)
    ]


def package_openai(output: Path) -> list[Path]:
    """One ZIP per plugin: OpenAI plugin.json and mcp.json at the root, with
    the plugin's assets, skills and notices beside them."""
    if output.exists():
        raise Invalid(f"{output} exists: use a fresh output directory")
    results = validate()
    output.mkdir(parents=True)
    built: list[Path] = []
    for plugin in results:
        root = ROOT / "plugins" / plugin["name"]
        openai_root = ROOT / "providers" / "openai" / plugin["name"]
        members: list[tuple[str, Path]] = [
            ("plugin.json", openai_root / "plugin.json"),
            ("mcp.json", openai_root / "mcp.json"),
            ("LICENSE", root / "LICENSE.txt"),
            ("NOTICE.md", root / "NOTICE.md"),
        ]
        members += package_assets_and_skills(root)
        archive = output / f"{plugin['name']}-openai-{plugin['version']}.zip"
        write_zip(archive, members)
        built.append(archive)
    return built


def write_zip(archive: Path, members: list[tuple[str, Path]]) -> str:
    """A reproducible ZIP: fixed dates and modes, members in the given order."""
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zipped:
        for arcname, path in members:
            info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            zipped.writestr(info, path.read_bytes())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_name(f"{archive.name}.sha256").write_text(f"{digest}  {archive.name}\n")
    return digest


def package_antigravity(output: Path, base_url: str | None = None) -> list[Path]:
    """One ZIP per plugin as Antigravity's marketplace serves them:
    plugin.json and mcp_config.json at the root, with the plugin's rules,
    skills, artwork and notices, and none of the other clients' files. With
    a base URL, also a marketplace.json listing each ZIP there by checksum."""
    if output.exists():
        raise Invalid(f"{output} exists: use a fresh output directory")
    if base_url is not None and not re.match(r"^https://[^\s]+[^/]$", base_url):
        raise Invalid("--base-url must be an https URL without a trailing slash")
    results = validate()
    output.mkdir(parents=True)
    built: list[Path] = []
    entries = []
    for plugin in results:
        root = ROOT / "plugins" / plugin["name"]
        manifest_path = ROOT / "providers/antigravity" / plugin["name"] / "plugin.json"
        members: list[tuple[str, Path]] = [
            ("plugin.json", manifest_path),
            ("mcp_config.json", root / "mcp_config.json"),
            ("README.md", root / "README.md"),
            ("LICENSE", root / "LICENSE.txt"),
            ("NOTICE.md", root / "NOTICE.md"),
        ]
        members += [(f"rules/{rule.name}", rule) for rule in sorted((root / "rules").glob("*.md"))]
        members += package_assets_and_skills(root)
        archive = output / f"{plugin['name']}-antigravity-{plugin['version']}.zip"
        digest = write_zip(archive, members)
        built.append(archive)
        manifest = load_json(manifest_path)
        entry = {key: manifest[key] for key in ("name", "displayName", "version", "description", "author", "homepage", "keywords", "license", "repository", "suggestedPrompts") if key in manifest}
        if base_url:
            entry["source"] = {"type": "archive", "url": f"{base_url}/{archive.name}", "sha256": digest}
        entries.append(entry)
    if base_url:
        claude_market = load_json(ROOT / MARKETPLACES[0])
        market = {
            "name": claude_market["name"],
            "description": claude_market.get("metadata", {}).get("description", ""),
            "plugins": entries,
        }
        (output / "marketplace.json").write_text(json.dumps(market, indent=2, ensure_ascii=False) + "\n")
    return built


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare-directory", help="remove internal sync notices and validate the submission")
    commands.add_parser("validate", help="check both plugins and the marketplaces")
    package = commands.add_parser("package-openai", help="build the OpenAI ZIPs")
    package.add_argument("--output", required=True, type=Path)
    agy = commands.add_parser("package-antigravity", help="build the Antigravity ZIPs (and, with --base-url, their marketplace.json)")
    agy.add_argument("--output", required=True, type=Path)
    agy.add_argument("--base-url", help="where the ZIPs will be published, such as a GitHub release's download URL")
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare-directory":
            prepare_directory()
        if args.command in ("validate", "prepare-directory"):
            for plugin in validate():
                print(f"ok  {plugin['name']} {plugin['version']} (skill {plugin['skill']} {plugin['skillVersion']})")
        elif args.command == "package-openai":
            for archive in package_openai(args.output.resolve()):
                print(f"built {archive}")
        else:
            for archive in package_antigravity(args.output.resolve(), args.base_url):
                print(f"built {archive}")
    except Invalid as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
