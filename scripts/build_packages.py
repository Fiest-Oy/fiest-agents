"""Build complete client bundles locally; no network, credentials or publishing."""

import argparse
import hashlib
import json
import posixpath
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = "https://mcp.fiest.io/mcp"
CLAUDE_PLUGIN_PATH = "plugins/fiest"
OPENAI_SCOPES = [
    "openid",
    "profile",
    "email",
    "offline_access",
    "fiest.restaurant.read",
    "fiest.analytics.read",
    "fiest.orders.read",
    "fiest.inventory.read",
    "fiest.menu.read",
    "fiest.organization.read",
    "fiest.accounting.read",
    "fiest.tasks.read",
    "fiest.tasks.write",
    "fiest.inventory.documents.read",
    "fiest.inventory.documents.write",
    "fiest.receipts.read",
    "fiest.invoicing.read",
    "fiest.invoicing.write",
    "fiest.campaigns.read",
    "fiest.campaigns.propose",
    "fiest.surplus.read",
    "fiest.surplus.propose",
    "fiest.accounting.corrections.write",
    "fiest.menu.structure.write",
    "fiest.menu.publish.write",
    "fiest.catalog.import.write",
    "fiest.inventory.import.write",
    "fiest.opening-hours.write"
]


def read_source(root, name):
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Source path escapes repository")
    path = root / relative
    if any((root / Path(*relative.parts[:i])).is_symlink()
           for i in range(1, len(relative.parts) + 1)):
        raise ValueError("Source symlinks are not allowed")
    if not path.is_file() or path.stat().st_size > 1_000_000:
        raise ValueError("Missing or oversized source file")
    return path.read_bytes()


def collect_skills(root, names):
    files = {}
    if not names or len(names) != len(set(names)):
        raise ValueError("Catalog must select distinct skills")
    for name in names:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError("Invalid skill name")
        prefix = "skills/" + name + "/"
        for path in sorted((root / prefix).rglob("*")):
            if path.is_symlink():
                raise ValueError("Skill symlinks are not allowed")
            if path.is_dir():
                continue
            if path.name.casefold() in {"agents.md", "claude.md"}:
                continue  # Local private instructions are never distribution files.
            rel = path.relative_to(root / prefix)
            allowed = rel.as_posix() == "SKILL.md" or (
                len(rel.parts) == 2 and (
                    rel.parts[0] == "references" and rel.suffix == ".md"
                    or rel.parts[0] == "examples" and rel.suffix in {".json", ".csv"}
                )
            )
            if not allowed:
                raise ValueError("Unreviewed skill file")
            target = prefix + rel.as_posix()
            files[target] = read_source(root, target)
        entry = files.get(prefix + "SKILL.md", b"").decode()
        if not entry.startswith("---\n") or not re.search(r"(?m)^name: " + re.escape(name) + r"$", entry):
            raise ValueError("Missing skill entry point or mismatched name")
    for name, data in files.items():
        if not name.endswith(".md"):
            continue
        for link in re.findall(r"\]\(([^)]+)\)", data.decode()):
            if link.startswith(("https://", "http://", "#")):
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), link.split("#")[0]))
            if target not in files:
                raise ValueError("Missing or escaping skill reference")
    return files


def bundle_files(root, provider, catalog, skills):
    manifest = "plugin.json" if provider == "openai" else ".claude-plugin/plugin.json"
    transport = "mcp.json" if provider == "openai" else ".mcp.json"
    files = {p: read_source(root, "providers/" + provider + "/" + p)
             for p in (manifest, transport, "README.md")}
    metadata = json.loads(files[manifest])
    if (metadata.get("name"), metadata.get("version"), metadata.get("license")) != (
            catalog["name"], catalog["packageVersion"], "MIT"):
        raise ValueError("Plugin identity, version or license mismatch")
    expected = {"mcpServers": {"fiest": {"type": "streamable-http" if provider == "openai" else "http", "url": ENDPOINT}}}
    if provider == "openai":
        expected["$schema"] = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
        expected["mcpServers"]["fiest"]["extensions"] = {"com.openai": {"auth": {
            "type": "oauth", "baseScopes": ["openid", "offline_access"],
            "defaultScopes": OPENAI_SCOPES,
        }}}
    if json.loads(files[transport]) != expected:
        raise ValueError("Unreviewed MCP endpoint or configuration")
    for name in ("LICENSE", "NOTICE.md", "assets/fiest-restaurants.png"):
        files[name] = read_source(root, name)
    return files | skills


def load_catalog(root):
    catalog = json.loads(read_source(root, "catalog.json"))
    if not re.fullmatch(r"\d+\.\d+\.\d+", catalog["packageVersion"]):
        raise ValueError("Invalid package version")
    return catalog


def sync_claude_plugin(root, *, check=False):
    """Copy the selected Anthropic bundle to its permanent GitHub source folder."""
    catalog = load_catalog(root)
    expected = bundle_files(root, "anthropic", catalog, collect_skills(root, catalog["skills"]))
    destination = root / CLAUDE_PLUGIN_PATH
    for path in (root / "plugins", destination):
        if path.is_symlink() or path.exists() and not path.is_dir():
            raise ValueError("Claude plugin destination must be a regular directory")
    actual = {}
    for path in sorted(destination.rglob("*")):
        if path.is_symlink():
            raise ValueError("Claude plugin symlinks are not allowed")
        if path.is_dir():
            continue
        name = path.relative_to(destination).as_posix()
        actual[name] = read_source(root, CLAUDE_PLUGIN_PATH + "/" + name)
    if set(actual) - set(expected):
        raise ValueError("Unexpected files in Claude plugin; inspect and remove them manually")
    if check:
        if actual != expected:
            raise ValueError("Claude plugin differs from its sources; run --sync-claude-plugin")
    else:
        for name, data in sorted(expected.items()):
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if actual.get(name) != data:
                path.write_bytes(data)
    return len(expected)


def build(root, output):
    catalog = load_catalog(root)
    version = catalog["packageVersion"]
    skills = collect_skills(root, catalog["skills"])
    targets = {p: bundle_files(root, p, catalog, skills) for p in ("openai", "anthropic")}
    output.mkdir(parents=True, exist_ok=False)
    report = {"version": version, "endpoint": ENDPOINT, "packages": {}}
    for provider, files in targets.items():
        name = "fiest-" + provider + "-" + version
        directory = output / name
        directory.mkdir()
        archive = output / (name + ".zip")
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zipped:
            for path, data in sorted(files.items()):
                target = directory / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                info = ZipInfo(path, (2026, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                zipped.writestr(info, data)
        with ZipFile(archive) as zipped:
            if zipped.testzip() or set(zipped.namelist()) != set(files):
                raise ValueError("Archive integrity check failed")
            if any(zipped.read(path) != data for path, data in files.items()):
                raise ValueError("Archive content check failed")
        report["packages"][provider] = {
            "archive": archive.name, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
            "files": {p: hashlib.sha256(d).hexdigest() for p, d in sorted(files.items())},
        }
    (output / "release-manifest.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--output", type=Path)
    action.add_argument("--sync-claude-plugin", action="store_true",
                        help="Refresh the committed plugins/fiest folder from canonical sources")
    action.add_argument("--check-claude-plugin", action="store_true",
                        help="Check plugins/fiest without changing files")
    args = parser.parse_args()
    if args.output:
        for provider, package in build(ROOT, args.output.resolve())["packages"].items():
            print(provider + ": " + package["archive"] + " sha256=" + package["sha256"])
    else:
        count = sync_claude_plugin(ROOT, check=args.check_claude_plugin)
        print(CLAUDE_PLUGIN_PATH + ": " + str(count) + " files " +
              ("match canonical sources" if args.check_claude_plugin else "synchronized"))
