import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_packages", ROOT / "scripts/build_packages.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

FIEST_SKILL = {"skills/fiest-mcp/" + name for name in (
    "SKILL.md",
    "examples/purchase-source.csv",
    "examples/purchase.json",
    "examples/stock-setup.json",
    "examples/stock-source.csv",
    "references/campaigns.md",
    "references/customer-invoicing.md",
    "references/document-files.md",
    "references/import-workflow.md",
    "references/report-recipes.md",
    "references/reviewed-changes.md",
    "references/surplus.md",
)}
FIEST_APP_SKILL = {"skills/fiest-app-mcp/SKILL.md"}
NOTICES = {"LICENSE", "NOTICE.md"}
# Every file of every bundle and committed plugin folder, exactly.
INVENTORIES = {
    "fiest-openai": {"plugin.json", "mcp.json", "README.md", "assets/fiest-restaurants.png"}
    | NOTICES | FIEST_SKILL,
    "fiest-anthropic": {".claude-plugin/plugin.json", ".mcp.json", "README.md",
                        "assets/fiest-restaurants.png"} | NOTICES | FIEST_SKILL,
    "fiest-cursor": {".cursor-plugin/plugin.json", "mcp.json", "README.md", "assets/logo.svg",
                     "rules/approved-changes-only.mdc"} | NOTICES | FIEST_SKILL,
    "fiest-app-openai": {"plugin.json", "mcp.json", "README.md", "assets/fiest-consumers.png"}
    | NOTICES | FIEST_APP_SKILL,
    "fiest-app-anthropic": {".claude-plugin/plugin.json", ".mcp.json", "README.md",
                            "assets/fiest-consumers.png"} | NOTICES | FIEST_APP_SKILL,
    "fiest-app-cursor": {".cursor-plugin/plugin.json", "mcp.json", "README.md", "assets/logo.svg",
                         "rules/no-invented-bookings.mdc"} | NOTICES | FIEST_APP_SKILL,
}
PLUGIN_FOLDERS = {
    "plugins/fiest": "fiest-anthropic",
    "plugins/fiest-app": "fiest-app-anthropic",
    "cursor/fiest": "fiest-cursor",
    "cursor/fiest-app": "fiest-app-cursor",
}
# The approved exports in fiest-internal-ai's brand/logo-exports/mcp-audiences-2026-10-03.
ARTWORK = {
    "assets/fiest-restaurants.png": "d8e0c37ec2e5af3e0a805816c4b82611fc26b45d58c24c09c850fcb949deb7bf",
    "assets/fiest-restaurants.svg": "f8720a42ffda51a5535b30ce5648ad40ca30cf1c889cccb403203c52f1eb6dc1",
    "assets/fiest-consumers.png": "60574018bff96834d69213da7282513ea6822faffbdf97552439899c07fdb432",
    "assets/fiest-consumers.svg": "8bc0708b8c73399a450eae5aafa3fa1ca8a8451bed2200da87e9ef5e16410164",
}
CONSUMER_SCOPES = ["fiest.consumer.rewards.read", "fiest.consumer.bookings.read",
                   "fiest.consumer.bookings.write", "fiest.consumer.history.read", "offline_access"]
TRANSPORTS = {
    ("fiest", "openai"): "providers/openai/mcp.json",
    ("fiest", "anthropic"): "providers/anthropic/.mcp.json",
    ("fiest", "cursor"): "providers/cursor/mcp.json",
    ("fiest-app", "openai"): "providers/fiest-app/openai/mcp.json",
    ("fiest-app", "anthropic"): "providers/fiest-app/anthropic/.mcp.json",
    ("fiest-app", "cursor"): "providers/fiest-app/cursor/mcp.json",
}


def folder_files(path):
    return {p.relative_to(path).as_posix(): p.read_bytes() for p in path.rglob("*") if p.is_file()}


class Packages(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "source"
        self.root.mkdir()
        for name in ("skills", "providers", "assets", ".cursor-plugin"):
            shutil.copytree(ROOT / name, self.root / name)
        for name in ["catalog.json", "LICENSE", "NOTICE.md"] + [
                p.name for p in ROOT.glob("skill-source*.json")]:
            shutil.copyfile(ROOT / name, self.root / name)

    def rewrite_json(self, path, change):
        path = self.root / path
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data))

    def test_exact_bundle_inventories(self):
        result = builder.build(self.root, self.base / "out")
        self.assertEqual(set(result["packages"]), set(INVENTORIES))
        for target, package in result["packages"].items():
            with ZipFile(self.base / "out" / package["archive"]) as archive:
                self.assertEqual(set(archive.namelist()), INVENTORIES[target], target)
            self.assertEqual(set(package["files"]), INVENTORIES[target], target)
            name = "fiest-app" if target.startswith("fiest-app-") else "fiest"
            self.assertEqual(package["endpoint"], builder.PACKAGES[name]["endpoint"])

    def test_exact_committed_plugin_inventories(self):
        for parent in ("plugins", "cursor"):
            self.assertEqual({p.name for p in (ROOT / parent).iterdir() if p.is_dir()}, {"fiest", "fiest-app"})
        for folder, target in PLUGIN_FOLDERS.items():
            self.assertEqual(set(folder_files(ROOT / folder)), INVENTORIES[target], folder)

    def test_complete_identical_skills_and_no_unselected_source(self):
        (self.root / "internal.txt").write_text("synthetic private marker")
        result = builder.build(self.root, self.base / "out")
        for name, skill in (("fiest", "fiest-mcp"), ("fiest-app", "fiest-app-mcp")):
            sources = {p.relative_to(self.root).as_posix(): p.read_bytes()
                       for p in (self.root / "skills" / skill).rglob("*") if p.is_file()}
            for provider in builder.PROVIDERS:
                package = result["packages"][name + "-" + provider]
                with ZipFile(self.base / "out" / package["archive"]) as archive:
                    self.assertNotIn("internal.txt", archive.namelist())
                    packaged = {p: archive.read(p) for p in archive.namelist() if p.startswith("skills/")}
                self.assertEqual(sources, packaged)

    def test_artwork_is_the_approved_export(self):
        for name, digest in ARTWORK.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)
        for package, logo in (("fiest", "fiest-restaurants.svg"), ("fiest-app", "fiest-consumers.svg")):
            self.assertEqual((ROOT / "cursor" / package / "assets/logo.svg").read_bytes(),
                             (ROOT / "assets" / logo).read_bytes())

    def test_consumer_transport_is_the_reviewed_endpoint(self):
        for provider in builder.PROVIDERS:
            server = json.loads((ROOT / TRANSPORTS["fiest-app", provider]).read_text())["mcpServers"]
            self.assertEqual(set(server), {"fiest-app"})
            self.assertEqual(server["fiest-app"]["url"], "https://app-mcp.fiest.io/mcp")
            self.assertNotIn("headers", server["fiest-app"])
        auth = json.loads((ROOT / TRANSPORTS["fiest-app", "openai"]).read_text())[
            "mcpServers"]["fiest-app"]["extensions"]["com.openai"]["auth"]
        self.assertEqual(auth, {"type": "oauth", "baseScopes": ["offline_access"],
                                "defaultScopes": CONSUMER_SCOPES})

    def test_private_instructions_never_enter_bundles(self):
        marker = b"SYNTHETIC_PRIVATE_INSTRUCTION_CANARY"
        for name in ("AGENTS.md", "CLAUDE.md", "skills/fiest-mcp/AGENTS.md",
                     "skills/fiest-mcp/references/CLAUDE.md", "skills/fiest-app-mcp/CLAUDE.md"):
            (self.root / name).write_bytes(marker)
        result = builder.build(self.root, self.base / "out")
        for package in result["packages"].values():
            with ZipFile(self.base / "out" / package["archive"]) as archive:
                for name in archive.namelist():
                    self.assertNotIn(Path(name).name.casefold(), {"agents.md", "claude.md"})
                    self.assertNotIn(marker, archive.read(name))
        for path in (self.base / "out").rglob("*"):
            if path.is_file():
                self.assertNotIn(Path(path).name.casefold(), {"agents.md", "claude.md"})
                self.assertNotIn(marker, path.read_bytes())

    def test_private_instructions_are_ignored_and_untracked(self):
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        self.assertFalse([p for p in tracked if Path(p).name.casefold() in {"agents.md", "claude.md"}])
        for name in ("AGENTS.md", "CLAUDE.md", "skills/fiest-mcp/AGENTS.md",
                     "skills/fiest-mcp/references/CLAUDE.md", "plugins/fiest/AGENTS.md",
                     "plugins/fiest/skills/fiest-mcp/CLAUDE.md", "skills/fiest-app-mcp/CLAUDE.md",
                     "plugins/fiest-app/AGENTS.md", "cursor/fiest/CLAUDE.md",
                     "cursor/fiest-app/skills/fiest-app-mcp/AGENTS.md"):
            self.assertEqual(subprocess.run(
                ["git", "check-ignore", "--no-index", "--quiet", name], cwd=ROOT,
                capture_output=True).returncode, 0)

    def test_reproducible_archives_and_existing_outputs_preserved(self):
        first = builder.build(self.root, self.base / "one")
        second = builder.build(self.root, self.base / "two")
        self.assertEqual(first, second)
        for package in first["packages"].values():
            self.assertEqual((self.base / "one" / package["archive"]).read_bytes(),
                             (self.base / "two" / package["archive"]).read_bytes())
        with self.assertRaises(FileExistsError):
            builder.build(self.root, self.base / "one")

    def test_source_symlink_refused(self):
        for name in ("assets/fiest-restaurants.png", "assets/fiest-consumers.svg"):
            path = self.root / name
            path.unlink()
            path.symlink_to(ROOT / name)
            with self.assertRaises(ValueError):
                builder.build(self.root, self.base / "out")
            path.unlink()
            shutil.copyfile(ROOT / name, path)

    def test_unknown_skill_file_refused(self):
        for skill in ("fiest-mcp", "fiest-app-mcp"):
            extra = self.root / "skills" / skill / ".env"
            extra.write_text("SYNTHETIC_FIXTURE=true")
            with self.assertRaises(ValueError):
                builder.build(self.root, self.base / "out")
            extra.unlink()

    def test_headers_or_alternate_endpoint_refused(self):
        for (package, _), path in TRANSPORTS.items():
            original = (self.root / path).read_text()
            for change in ({"headers": {"Authorization": "synthetic"}}, {"url": "https://example.invalid/mcp"},
                           {"url": builder.PACKAGES["fiest" if package == "fiest-app" else "fiest-app"]["endpoint"]}):
                self.rewrite_json(path, lambda data: data["mcpServers"][package].update(change))
                with self.assertRaises(ValueError, msg=path):
                    builder.build(self.root, self.base / "out")
                (self.root / path).write_text(original)

    def test_missing_reference_or_version_mismatch_refused(self):
        reference = self.root / "skills/fiest-mcp/references/report-recipes.md"
        reference.unlink()
        with self.assertRaises(ValueError):
            builder.build(self.root, self.base / "out")
        shutil.copyfile(ROOT / "skills/fiest-mcp/references/report-recipes.md", reference)
        for manifest in ("providers/anthropic/.claude-plugin/plugin.json",
                         "providers/cursor/.cursor-plugin/plugin.json",
                         "providers/fiest-app/openai/plugin.json",
                         "providers/fiest-app/anthropic/.claude-plugin/plugin.json",
                         "providers/fiest-app/cursor/.cursor-plugin/plugin.json"):
            original = (self.root / manifest).read_text()
            self.rewrite_json(manifest, lambda data: data.update(version="0.0.1"))
            with self.assertRaises(ValueError, msg=manifest):
                builder.build(self.root, self.base / "out")
            (self.root / manifest).write_text(original)

    def test_missing_artwork_refused(self):
        self.rewrite_json("providers/fiest-app/anthropic/.claude-plugin/plugin.json",
                          lambda data: data.update(icon="./assets/fiest-unknown.png"))
        with self.assertRaises(ValueError):
            builder.build(self.root, self.base / "out")

    def test_openai_auth_rejects_secrets_and_unapproved_scopes(self):
        for package, path in (("fiest", "providers/openai/mcp.json"),
                              ("fiest-app", "providers/fiest-app/openai/mcp.json")):
            original = (self.root / path).read_text()
            for change in ({"clientSecret": "synthetic-not-a-secret"},
                           {"defaultScopes": ["unapproved:write"]},
                           {"baseScopes": ["openid", "offline_access"] if package == "fiest-app" else ["offline_access"]}):
                self.rewrite_json(path, lambda data: data["mcpServers"][package]["extensions"][
                    "com.openai"]["auth"].update(change))
                with self.assertRaises(ValueError, msg=path):
                    builder.build(self.root, self.base / "out")
                (self.root / path).write_text(original)

    def test_cursor_rules_must_always_apply(self):
        rule = self.root / "providers/fiest-app/cursor/rules/no-invented-bookings.mdc"
        original = rule.read_text()
        for text in (original.replace("alwaysApply: true", "alwaysApply: false"),
                     original.replace("description:", "summary:"), original.split("---\n", 2)[2]):
            rule.write_text(text)
            with self.assertRaises(ValueError):
                builder.build(self.root, self.base / "out")
        rule.write_text(original)
        (rule.parent / "notes.txt").write_text("synthetic")
        with self.assertRaises(ValueError):
            builder.build(self.root, self.base / "out")

    def test_catalog_must_list_the_reviewed_packages(self):
        changes = (lambda data: data["packages"].reverse(),
                   lambda data: data["packages"].pop(),
                   lambda data: data["packages"].append({"name": "fiest-other", "packageVersion": "0.1.0",
                                                         "skills": ["fiest-app-mcp"]}),
                   lambda data: data["packages"][1].update(packageVersion="1"),
                   lambda data: data.update(name="fiest"))
        original = (self.root / "catalog.json").read_text()
        for change in changes:
            self.rewrite_json("catalog.json", change)
            with self.assertRaises(ValueError):
                builder.build(self.root, self.base / "out")
            (self.root / "catalog.json").write_text(original)

    def test_committed_plugins_match_generated_bundles(self):
        builder.sync_plugins(ROOT, check=True)

    def test_plugin_sync_restores_drift_and_matches_archives(self):
        builder.sync_plugins(self.root)
        result = builder.build(self.root, self.base / "out")
        for folder, target in PLUGIN_FOLDERS.items():
            with ZipFile(self.base / "out" / result["packages"][target]["archive"]) as archive:
                self.assertEqual(folder_files(self.root / folder),
                                 {p: archive.read(p) for p in archive.namelist()})
        for entry in (self.root / "plugins/fiest/skills/fiest-mcp/SKILL.md",
                      self.root / "cursor/fiest-app/rules/no-invented-bookings.mdc"):
            expected = entry.read_bytes()
            entry.write_text("synthetic drift")
            with self.assertRaises(ValueError):
                builder.sync_plugins(self.root, check=True)
            self.assertEqual(entry.read_text(), "synthetic drift")
            builder.sync_plugins(self.root)
            self.assertEqual(entry.read_bytes(), expected)
        builder.sync_plugins(self.root, check=True)

    def test_plugin_sync_preserves_and_rejects_unexpected_files(self):
        builder.sync_plugins(self.root)
        for unexpected in (self.root / "plugins/fiest-app/CLAUDE.md", self.root / "cursor/fiest/CLAUDE.md",
                           self.root / "cursor/fiest-old/README.md"):
            unexpected.parent.mkdir(exist_ok=True)
            unexpected.write_text("SYNTHETIC_PRIVATE_INSTRUCTION_CANARY")
            for check in (True, False):
                with self.assertRaises(ValueError):
                    builder.sync_plugins(self.root, check=check)
            self.assertEqual(unexpected.read_text(), "SYNTHETIC_PRIVATE_INSTRUCTION_CANARY")
            unexpected.unlink()
        shutil.rmtree(self.root / "cursor/fiest-old")
        builder.sync_plugins(self.root, check=True)

    def test_plugin_sync_refuses_symlink_destinations(self):
        outside = self.base / "outside"
        outside.mkdir()
        for parent in ("plugins", "cursor"):
            (self.root / parent).symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                builder.sync_plugins(self.root)
            self.assertEqual(list(outside.iterdir()), [])
            (self.root / parent).unlink()
        builder.sync_plugins(self.root)
        for folder in ("plugins/fiest-app", "cursor/fiest-app"):
            entry = self.root / folder / "README.md"
            entry.unlink()
            entry.symlink_to(outside / "README.md")
            with self.assertRaises(ValueError):
                builder.sync_plugins(self.root)
            self.assertEqual(list(outside.iterdir()), [])
            entry.unlink()
        builder.sync_plugins(self.root)
        builder.sync_plugins(self.root, check=True)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Requires named pipe support")
    def test_plugin_sync_refuses_nonregular_files(self):
        builder.sync_plugins(self.root)
        entry = self.root / "cursor/fiest-app/README.md"
        entry.unlink()
        os.mkfifo(entry)
        for check in (True, False):
            with self.assertRaises(ValueError):
                builder.sync_plugins(self.root, check=check)

    def test_cursor_marketplace_matches_the_template_validator(self):
        builder.sync_plugins(self.root)
        catalog = builder.load_catalog(self.root)
        marketplace = builder.CURSOR_MARKETPLACE
        changes = {
            marketplace: (lambda data: data.update(name="Fiest Plugins"),
                          lambda data: data.update(owner={"email": "founders@fiest.io"}),
                          lambda data: data.update(homepage="https://fiest.io"),
                          lambda data: data["metadata"].update(pluginRoot="cursor"),
                          lambda data: data["plugins"].pop(),
                          lambda data: data["plugins"].reverse(),
                          lambda data: data["plugins"][1].update(name="fiest-ap"),
                          lambda data: data["plugins"][1].update(source="./plugins/fiest-app"),
                          lambda data: data["plugins"][1].update(source="./cursor/../plugins/fiest-app"),
                          lambda data: data["plugins"][0].update(description="Synthetic")),
            "cursor/fiest-app/.cursor-plugin/plugin.json": (
                lambda data: data.update(name="fiest-application"),
                lambda data: data.update(logo="assets/missing.svg"),
                lambda data: data.update(logo="../assets/logo.svg"),
                lambda data: data.update(rules=["rules/missing.mdc"])),
        }
        for path, edits in changes.items():
            original = (self.root / path).read_text()
            for change in edits:
                self.rewrite_json(path, change)
                with self.assertRaises(ValueError, msg=path):
                    builder.check_cursor_marketplace(self.root, catalog)
                (self.root / path).write_text(original)
        for path, edit in (("cursor/fiest/rules/approved-changes-only.mdc",
                            lambda text: text.replace("description:", "summary:")),
                           ("cursor/fiest-app/skills/fiest-app-mcp/SKILL.md",
                            lambda text: text.replace("name: fiest-app-mcp\n", "")),
                           ("cursor/fiest/skills/fiest-mcp/SKILL.md", lambda text: text.split("---\n", 2)[2])):
            original = (self.root / path).read_text()
            (self.root / path).write_text(edit(original))
            with self.assertRaises(ValueError, msg=path):
                builder.check_cursor_marketplace(self.root, catalog)
            (self.root / path).write_text(original)
        builder.check_cursor_marketplace(self.root, catalog)

    def test_skill_source_manifests_describe_the_committed_skills(self):
        manifest = json.loads((ROOT / "skill-source.fiest-app-mcp.json").read_text())
        self.assertEqual((manifest["skill"], manifest["version"]), ("fiest-app-mcp", "0.1.0"))
        builder.check_skill_sources(ROOT, builder.load_catalog(ROOT))
        catalog = builder.load_catalog(self.root)
        entry = self.root / "skills/fiest-app-mcp/SKILL.md"
        original = entry.read_bytes()
        entry.write_bytes(original + b"\nSynthetic local edit.\n")
        with self.assertRaises(ValueError):
            builder.check_skill_sources(self.root, catalog)
        entry.write_bytes(original)
        (self.root / "skills/fiest-app-mcp/CLAUDE.md").write_text("synthetic private notes")
        builder.check_skill_sources(self.root, catalog)
        (self.root / "skill-source.fiest-other.json").write_text("{}")
        with self.assertRaises(ValueError):
            builder.check_skill_sources(self.root, catalog)


if __name__ == "__main__":
    unittest.main()
