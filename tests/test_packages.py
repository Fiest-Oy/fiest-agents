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


class Packages(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "source"
        self.root.mkdir()
        for name in ("skills", "providers", "assets"):
            shutil.copytree(ROOT / name, self.root / name)
        for name in ("catalog.json", "LICENSE", "NOTICE.md"):
            shutil.copyfile(ROOT / name, self.root / name)

    def test_complete_identical_skills_and_no_unselected_source(self):
        (self.root / "internal.txt").write_text("synthetic private marker")
        result = builder.build(self.root, self.base / "out")
        inventories = []
        for package in result["packages"].values():
            with ZipFile(self.base / "out" / package["archive"]) as archive:
                self.assertNotIn("internal.txt", archive.namelist())
                sources = {p.relative_to(self.root).as_posix(): p.read_bytes()
                           for p in (self.root / "skills").rglob("*") if p.is_file()}
                packaged = {p: archive.read(p) for p in archive.namelist() if p.startswith("skills/")}
                self.assertEqual(sources, packaged)
                inventories.append(packaged)
        self.assertEqual(*inventories)

    def test_private_instructions_never_enter_bundles(self):
        marker = b"SYNTHETIC_PRIVATE_INSTRUCTION_CANARY"
        for name in ("AGENTS.md", "CLAUDE.md", "skills/fiest-mcp/AGENTS.md",
                     "skills/fiest-mcp/references/CLAUDE.md"):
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
                     "plugins/fiest/skills/fiest-mcp/CLAUDE.md"):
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
        path = self.root / "assets/fiest-restaurants.png"
        path.unlink()
        path.symlink_to(ROOT / "assets/fiest-restaurants.png")
        with self.assertRaises(ValueError):
            builder.build(self.root, self.base / "out")

    def test_unknown_skill_file_refused(self):
        (self.root / "skills/fiest-mcp/.env").write_text("SYNTHETIC_FIXTURE=true")
        with self.assertRaises(ValueError):
            builder.build(self.root, self.base / "out")

    def test_headers_or_alternate_endpoint_refused(self):
        path = self.root / "providers/openai/mcp.json"
        original = json.loads(path.read_text())
        for change in ({"headers": {"Authorization": "synthetic"}}, {"url": "https://example.invalid/mcp"}):
            data = json.loads(json.dumps(original))
            data["mcpServers"]["fiest"].update(change)
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                builder.build(self.root, self.base / "out")

    def test_missing_reference_or_version_mismatch_refused(self):
        reference = self.root / "skills/fiest-mcp/references/report-recipes.md"
        reference.unlink()
        with self.assertRaises(ValueError):
            builder.build(self.root, self.base / "out")
        shutil.copyfile(ROOT / "skills/fiest-mcp/references/report-recipes.md", reference)
        manifest = self.root / "providers/anthropic/.claude-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        data["version"] = "0.0.1"
        manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            builder.build(self.root, self.base / "out")

    def test_openai_auth_rejects_secrets_and_unapproved_scopes(self):
        path = self.root / "providers/openai/mcp.json"
        original = json.loads(path.read_text())
        for change in ({"clientSecret": "synthetic-not-a-secret"},
                       {"defaultScopes": ["unapproved:write"]}):
            data = json.loads(json.dumps(original))
            data["mcpServers"]["fiest"]["extensions"]["com.openai"]["auth"].update(change)
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                builder.build(self.root, self.base / "out")


    def test_committed_claude_plugin_matches_generated_bundle(self):
        builder.sync_claude_plugin(ROOT, check=True)

    def test_claude_plugin_sync_restores_drift_and_matches_archive(self):
        builder.sync_claude_plugin(self.root)
        plugin = self.root / builder.CLAUDE_PLUGIN_PATH
        result = builder.build(self.root, self.base / "out")
        with ZipFile(self.base / "out" / result["packages"]["anthropic"]["archive"]) as archive:
            committed = {p.relative_to(plugin).as_posix(): p.read_bytes()
                         for p in plugin.rglob("*") if p.is_file()}
            self.assertEqual(committed, {p: archive.read(p) for p in archive.namelist()})
        entry = plugin / "skills/fiest-mcp/SKILL.md"
        expected = entry.read_bytes()
        entry.write_text("synthetic drift")
        with self.assertRaises(ValueError):
            builder.sync_claude_plugin(self.root, check=True)
        self.assertEqual(entry.read_text(), "synthetic drift")
        builder.sync_claude_plugin(self.root)
        self.assertEqual(entry.read_bytes(), expected)
        builder.sync_claude_plugin(self.root, check=True)

    def test_claude_plugin_sync_preserves_and_rejects_unexpected_files(self):
        builder.sync_claude_plugin(self.root)
        plugin = self.root / builder.CLAUDE_PLUGIN_PATH
        unexpected = plugin / "CLAUDE.md"
        unexpected.write_text("SYNTHETIC_PRIVATE_INSTRUCTION_CANARY")
        for check in (True, False):
            with self.assertRaises(ValueError):
                builder.sync_claude_plugin(self.root, check=check)
        self.assertEqual(unexpected.read_text(), "SYNTHETIC_PRIVATE_INSTRUCTION_CANARY")

    def test_claude_plugin_sync_refuses_symlink_destinations(self):
        outside = self.base / "outside"
        outside.mkdir()
        (self.root / "plugins").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            builder.sync_claude_plugin(self.root)
        self.assertEqual(list(outside.iterdir()), [])
        (self.root / "plugins").unlink()
        builder.sync_claude_plugin(self.root)
        entry = self.root / builder.CLAUDE_PLUGIN_PATH / "README.md"
        entry.unlink()
        entry.symlink_to(outside / "README.md")
        with self.assertRaises(ValueError):
            builder.sync_claude_plugin(self.root)
        self.assertEqual(list(outside.iterdir()), [])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Requires named pipe support")
    def test_claude_plugin_sync_refuses_nonregular_files(self):
        builder.sync_claude_plugin(self.root)
        entry = self.root / builder.CLAUDE_PLUGIN_PATH / "README.md"
        entry.unlink()
        os.mkfifo(entry)
        for check in (True, False):
            with self.assertRaises(ValueError):
                builder.sync_claude_plugin(self.root, check=check)


if __name__ == "__main__":
    unittest.main()
