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
FIEST_APP_ENDPOINT = "https://app-mcp.fiest.io/mcp"
FIEST_APP_OPENAI_SCOPES = [
    "fiest.consumer.rewards.read",
    "fiest.consumer.bookings.read",
    "fiest.consumer.bookings.write",
    "fiest.consumer.history.read",
    "offline_access"
]

# The reviewed transport and artwork of each package in catalog.json. A
# package's name is also its MCP server key and its plugin folder name.
PACKAGES = {
    "fiest": {
        "endpoint": ENDPOINT,
        "providers": "providers",
        "artwork": "assets/fiest-restaurants.png",
        "logo": "assets/fiest-restaurants.svg",
        "openaiAuth": {"baseScopes": ["openid", "offline_access"], "defaultScopes": OPENAI_SCOPES},
    },
    "fiest-app": {
        "endpoint": FIEST_APP_ENDPOINT,
        "providers": "providers/fiest-app",
        "artwork": "assets/fiest-consumers.png",
        "logo": "assets/fiest-consumers.svg",
        "openaiAuth": {"baseScopes": ["offline_access"], "defaultScopes": FIEST_APP_OPENAI_SCOPES},
    },
}
PROVIDERS = ("openai", "anthropic", "cursor")
MANIFESTS = {"openai": "plugin.json", "anthropic": ".claude-plugin/plugin.json",
             "cursor": ".cursor-plugin/plugin.json"}
TRANSPORTS = {"openai": "mcp.json", "anthropic": ".mcp.json", "cursor": "mcp.json"}
# Committed plugin folders, generated from the sources: Claude and Cursor
# install from these paths, and the Cursor marketplace lists the latter.
PLUGIN_FOLDERS = {"anthropic": "plugins", "cursor": "cursor"}
CURSOR_MARKETPLACE = ".cursor-plugin/marketplace.json"
# Skill, plugin, rule and marketplace names; stricter than Cursor's own patterns.
KEBAB = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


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
        if not KEBAB.fullmatch(name):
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


def frontmatter(data):
    """The flat `key: value` lines of a Markdown file's YAML frontmatter, as Cursor's
    template validator reads them, or None when there is none."""
    text = data.decode().replace("\r\n", "\n")
    end = text.find("\n---\n", 4)
    if not text.startswith("---\n") or end < 0:
        return None
    fields = {}
    for line in text[4:end].split("\n"):
        if line.strip() and not line.strip().startswith("#") and ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def cursor_rules(root, source):
    """Every `rules/*.mdc` file of a Cursor adapter: reviewed, always-applied rules."""
    directory = root / source / "rules"
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Cursor adapter needs a rules directory")
    rules = {}
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix != ".mdc" or not KEBAB.fullmatch(path.stem):
            raise ValueError("Unreviewed Cursor rule file")
        data = read_source(root, source + "rules/" + path.name)
        fields = frontmatter(data)
        if not fields or not fields.get("description") or fields.get("alwaysApply") != "true":
            raise ValueError("Cursor rule needs a description and alwaysApply: true")
        rules["rules/" + path.name] = data
    if not rules:
        raise ValueError("Cursor adapter needs a rule")
    return rules


def manifest_paths(value):
    """Local paths a manifest names, such as its icon and logos."""
    if isinstance(value, dict):
        return [p for item in value.values() for p in manifest_paths(item)]
    if isinstance(value, list):
        return [p for item in value for p in manifest_paths(item)]
    if isinstance(value, str) and value.startswith(("./", "assets/")):
        return [posixpath.normpath(value)]
    return []


def bundle_files(root, provider, package, skills):
    name = package["name"]
    spec = PACKAGES[name]
    source = spec["providers"] + "/" + provider + "/"
    manifest, transport = MANIFESTS[provider], TRANSPORTS[provider]
    files = {p: read_source(root, source + p) for p in (manifest, transport, "README.md")}
    if provider == "cursor":
        files |= cursor_rules(root, source)
    metadata = json.loads(files[manifest])
    if (metadata.get("name"), metadata.get("version"), metadata.get("license")) != (
            name, package["packageVersion"], "MIT"):
        raise ValueError("Plugin identity, version or license mismatch")
    server = {"url": spec["endpoint"]}
    if provider != "cursor":
        server = {"type": "streamable-http" if provider == "openai" else "http"} | server
    expected = {"mcpServers": {name: server}}
    if provider == "openai":
        expected["$schema"] = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
        server["extensions"] = {"com.openai": {"auth": {"type": "oauth"} | spec["openaiAuth"]}}
    if json.loads(files[transport]) != expected:
        raise ValueError("Unreviewed MCP endpoint or configuration")
    for notice in ("LICENSE", "NOTICE.md"):
        files[notice] = read_source(root, notice)
    if provider == "cursor":
        files["assets/logo.svg"] = read_source(root, spec["logo"])
    else:
        files[spec["artwork"]] = read_source(root, spec["artwork"])
    if any(path not in files for path in manifest_paths(metadata)):
        raise ValueError("Plugin manifest names missing artwork")
    return files | skills


def load_catalog(root):
    catalog = json.loads(read_source(root, "catalog.json"))
    packages = catalog.get("packages") if isinstance(catalog, dict) else None
    if not isinstance(catalog, dict) or set(catalog) != {"packages"} or not isinstance(packages, list) or any(
            not isinstance(p, dict) or set(p) != {"name", "packageVersion", "skills"} for p in packages):
        raise ValueError("Catalog must list packages with a name, version and skills")
    if [p["name"] for p in packages] != list(PACKAGES):
        raise ValueError("Catalog must list the reviewed packages")
    for package in packages:
        if not isinstance(package["packageVersion"], str) or not re.fullmatch(
                r"\d+\.\d+\.\d+", package["packageVersion"]):
            raise ValueError("Invalid package version")
    return catalog


def generated_plugins(root, catalog):
    """Each committed plugin folder and the exact files it must hold."""
    plugins = {}
    for package in catalog["packages"]:
        skills = collect_skills(root, package["skills"])
        for provider, folder in PLUGIN_FOLDERS.items():
            plugins[folder + "/" + package["name"]] = bundle_files(root, provider, package, skills)
    return plugins


def committed_files(root, folder):
    destination = root / folder
    actual = {}
    for path in sorted(destination.rglob("*")):
        if path.is_symlink():
            raise ValueError("Plugin symlinks are not allowed")
        if path.is_dir():
            continue
        name = path.relative_to(destination).as_posix()
        actual[name] = read_source(root, folder + "/" + name)
    return actual


def sync_plugins(root, *, check=False):
    """Copy the Claude and Cursor bundles to their permanent GitHub source folders."""
    catalog = load_catalog(root)
    expected = generated_plugins(root, catalog)
    for parent in PLUGIN_FOLDERS.values():
        path = root / parent
        if path.is_symlink() or path.exists() and not path.is_dir():
            raise ValueError("Plugin destination must be a regular directory")
        if path.is_dir() and {p.name for p in path.iterdir() if p.is_dir() or p.is_symlink()} - {
                p.split("/", 1)[1] for p in expected if p.startswith(parent + "/")}:
            raise ValueError("Unexpected plugin folder; inspect and remove it manually")
    actual = {}
    for folder in expected:
        path = root / folder
        if path.is_symlink() or path.exists() and not path.is_dir():
            raise ValueError("Plugin destination must be a regular directory")
        actual[folder] = committed_files(root, folder)
        if set(actual[folder]) - set(expected[folder]):
            raise ValueError("Unexpected files in " + folder + "; inspect and remove them manually")
    if check:
        if actual != expected:
            raise ValueError("Plugins differ from their sources; run --sync-plugins")
    else:
        for folder, files in expected.items():
            for name, data in sorted(files.items()):
                path = root / folder / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if actual[folder].get(name) != data:
                    path.write_bytes(data)
    check_cursor_marketplace(root, catalog)
    check_skill_sources(root, catalog)
    return {folder: len(files) for folder, files in expected.items()}


def check_cursor_marketplace(root, catalog):
    """The checks of Cursor's plugin template validator, plus the package catalog."""
    marketplace = json.loads(read_source(root, CURSOR_MARKETPLACE))
    if not isinstance(marketplace, dict) or set(marketplace) - {"name", "owner", "metadata", "plugins"}:
        raise ValueError("Unreviewed Cursor marketplace field")
    if not isinstance(marketplace.get("name"), str) or not KEBAB.fullmatch(marketplace["name"]):
        raise ValueError("Cursor marketplace name must be kebab-case")
    owner = marketplace.get("owner")
    if not isinstance(owner, dict) or not isinstance(owner.get("name"), str) or not owner["name"]:
        raise ValueError("Cursor marketplace needs owner.name")
    metadata = marketplace.get("metadata", {})
    if not isinstance(metadata, dict) or set(metadata) - {"description", "version"} or (
            "version" in metadata and not re.fullmatch(r"\d+\.\d+\.\d+", str(metadata["version"]))):
        raise ValueError("Unreviewed Cursor marketplace metadata")
    entries = marketplace.get("plugins")
    if not isinstance(entries, list) or [
            e.get("name") if isinstance(e, dict) else None for e in entries] != [
            p["name"] for p in catalog["packages"]]:
        raise ValueError("Cursor marketplace must list every catalog package once, in order")
    for entry in entries:
        name = entry["name"]
        folder = PLUGIN_FOLDERS["cursor"] + "/" + name
        if set(entry) - {"name", "source", "description"} or not KEBAB.fullmatch(name):
            raise ValueError("Cursor marketplace entries need a kebab-case name")
        if entry.get("source") != "./" + folder:
            raise ValueError("Cursor marketplace source must be ./" + folder)
        plugin = json.loads(read_source(root, folder + "/" + MANIFESTS["cursor"]))
        if plugin.get("name") != name:
            raise ValueError("Cursor marketplace name does not match plugin.json")
        if entry.get("description") != plugin.get("description"):
            raise ValueError("Cursor marketplace description does not match plugin.json")
        for field in ("logo", "rules", "skills", "agents", "commands", "hooks", "mcpServers"):
            value = plugin.get(field)
            for path in value if isinstance(value, list) else [] if value is None else [value]:
                if isinstance(path, dict):
                    path = path.get("path") or path.get("file")
                if not isinstance(path, str) or path.startswith(("http://", "https://")):
                    continue
                normal = posixpath.normpath(path)
                if posixpath.isabs(path) or normal == ".." or normal.startswith("../") or not (
                        root / folder / normal).exists():
                    raise ValueError("Cursor plugin " + name + " names a missing or escaping path: " + path)
        required = {"rules": ("description",), "skills": ("name", "description"),
                    "agents": ("name", "description"), "commands": ("name", "description")}
        for component, keys in required.items():
            for path in sorted((root / folder / component).rglob("*")):
                if not path.is_file():
                    continue
                if component == "skills" and path.name != "SKILL.md":
                    continue
                if component != "skills" and path.suffix not in {".md", ".mdc", ".markdown", ".txt"}:
                    continue
                fields = frontmatter(path.read_bytes())
                if not fields or any(not fields.get(key) for key in keys):
                    raise ValueError("Cursor " + component + " file needs frontmatter " + ", ".join(keys)
                                     + ": " + path.relative_to(root).as_posix())


def skill_source_name(skill):
    """fiest-services' manifest for a copied skill; the first skill kept the original name."""
    return "skill-source.json" if skill == "fiest-mcp" else "skill-source." + skill + ".json"


def skill_tree(directory, prefix=""):
    """A skill folder's files in fiest-services' order: each level sorted, folders in place."""
    files = []
    for path in sorted(directory.iterdir(), key=lambda p: p.name):
        if path.name.casefold() in {"agents.md", "claude.md"}:
            continue  # Local private instructions, as in collect_skills.
        files += skill_tree(path, prefix + path.name + "/") if path.is_dir() else [prefix + path.name]
    return files


def check_skill_sources(root, catalog):
    """A fiest-services copy manifest, where present, must describe the committed skill exactly."""
    skills = [s for p in catalog["packages"] for s in p["skills"]]
    expected = {skill_source_name(s): s for s in skills}
    present = sorted(p.name for p in root.glob("skill-source*.json"))
    if set(present) - set(expected):
        raise ValueError("Unexpected skill source manifest")
    for name in present:
        skill = expected[name]
        manifest = json.loads(read_source(root, name))
        directory = root / "skills" / skill
        hashes = {f: hashlib.sha256(read_source(root, "skills/" + skill + "/" + f)).hexdigest()
                  for f in skill_tree(directory)}
        fingerprint = hashlib.sha256("".join(f + "\0" + h + "\n" for f, h in hashes.items()).encode()).hexdigest()
        version = re.search(r'(?m)^  version: "(\d+\.\d+\.\d+)"$', (directory / "SKILL.md").read_text())
        if (manifest.get("skill"), manifest.get("files"), manifest.get("fingerprint"), manifest.get("version")) != (
                skill, hashes, fingerprint, version and version.group(1)):
            raise ValueError("skills/" + skill + " differs from " + name + "; run the sync in fiest-services")


def build(root, output):
    catalog = load_catalog(root)
    targets = {}
    for package in catalog["packages"]:
        skills = collect_skills(root, package["skills"])
        for provider in PROVIDERS:
            targets[package["name"] + "-" + provider] = (package, bundle_files(root, provider, package, skills))
    output.mkdir(parents=True, exist_ok=False)
    report = {"packages": {}}
    for target, (package, files) in targets.items():
        name = target + "-" + package["packageVersion"]
        directory = output / name
        directory.mkdir()
        archive = output / (name + ".zip")
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zipped:
            for path, data in sorted(files.items()):
                destination = directory / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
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
        report["packages"][target] = {
            "version": package["packageVersion"], "endpoint": PACKAGES[package["name"]]["endpoint"],
            "archive": archive.name, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
            "files": {p: hashlib.sha256(d).hexdigest() for p, d in sorted(files.items())},
        }
    (output / "release-manifest.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--output", type=Path)
    action.add_argument("--sync-plugins", action="store_true",
                        help="Refresh the committed plugins/ and cursor/ folders from canonical sources")
    action.add_argument("--check-plugins", action="store_true",
                        help="Check plugins/, cursor/ and the Cursor marketplace without changing files")
    action.add_argument("--sync-claude-plugin", action="store_true", dest="sync_plugins",
                        help="Older name for --sync-plugins")
    action.add_argument("--check-claude-plugin", action="store_true", dest="check_plugins",
                        help="Older name for --check-plugins")
    args = parser.parse_args()
    if args.output:
        for target, package in build(ROOT, args.output.resolve())["packages"].items():
            print(target + ": " + package["archive"] + " sha256=" + package["sha256"])
    else:
        for folder, count in sync_plugins(ROOT, check=args.check_plugins).items():
            print(folder + ": " + str(count) + " files " +
                  ("match canonical sources" if args.check_plugins else "synchronized"))
        print(CURSOR_MARKETPLACE + ": lists " + ", ".join(p["name"] for p in load_catalog(ROOT)["packages"]))
