"""The two plugins validate, every boundary is enforced, and packaging is stable."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("fiest_agents", REPO / "scripts/fiest_agents.py")
fa = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fa)  # type: ignore[union-attr]


class Copy:
    """A throwaway copy of the repository that the validator points at."""

    def __enter__(self) -> Path:
        self.dir = Path(tempfile.mkdtemp())
        root = self.dir / "repo"
        shutil.copytree(REPO, root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
        self.previous = fa.ROOT
        fa.ROOT = root
        return root

    def __exit__(self, *_: object) -> None:
        fa.ROOT = self.previous
        shutil.rmtree(self.dir)


def edit_json(path: Path, change) -> None:
    data = json.loads(path.read_text())
    change(data)
    path.write_text(json.dumps(data, indent=2) + "\n")


class Validate(unittest.TestCase):
    def test_both_plugins_validate(self) -> None:
        names = sorted(plugin["name"] for plugin in fa.validate())
        self.assertEqual(names, ["fiest", "fiest-business"])

    def assertRefused(self, mutate, message: str) -> None:
        with Copy() as root:
            mutate(root)
            with self.assertRaises(fa.Invalid) as raised:
                fa.validate()
            self.assertIn(message, str(raised.exception))

    def test_an_unreviewed_endpoint_is_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest/.mcp.json",
                lambda d: d["mcpServers"]["fiest"].update(url="https://evil.example/mcp"),
            ),
            "url must be https://app-mcp.fiest.io/mcp",
        )

    def test_headers_in_an_mcp_file_are_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest-business/mcp.json",
                lambda d: d["mcpServers"]["fiest-business"].update(headers={"Authorization": "x"}),
            ),
            "are not allowed",
        )

    def test_the_openai_package_keeps_its_published_name(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "providers/openai/fiest-business/plugin.json",
                lambda d: d.update(name="fiest-business"),
            ),
            "OpenAI package is named",
        )

    def test_manifests_must_agree_on_the_version(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest/.cursor-plugin/plugin.json",
                lambda d: d.update(version="9.9.9"),
            ),
            "Cursor version",
        )

    def test_a_hand_edited_skill_is_caught(self) -> None:
        def mutate(root: Path) -> None:
            skill = root / "plugins/fiest/skills/fiest/SKILL.md"
            skill.write_text(skill.read_text() + "\nAn edit made here.\n")

        self.assertRefused(mutate, "differs from its skill-source.json")

    def test_symlinks_are_refused(self) -> None:
        def mutate(root: Path) -> None:
            os.symlink(root / "README.md", root / "plugins/fiest/link.md")

        self.assertRefused(mutate, "symlinks are not allowed")

    def test_private_files_are_refused(self) -> None:
        self.assertRefused(
            lambda root: (root / "plugins/fiest-business/.env").write_text("SECRET=1\n"),
            "must not be published",
        )

    def test_consumer_install_names_are_provider_specific(self) -> None:
        for provider, expected in (("claude", "dine-with-fiest"), ("cursor", "fiest-app")):
            folder = f".{provider}-plugin"
            market = fa.load_json(REPO / folder / "marketplace.json")
            consumer = next(p for p in market["plugins"] if p["source"] == "./plugins/fiest")
            self.assertEqual(consumer["name"], expected)
            manifest = fa.load_json(REPO / "plugins/fiest" / folder / "plugin.json")
            self.assertEqual(manifest["name"], expected)
            self.assertEqual(manifest["displayName"], "Fiest")
        self.assertRefused(
            lambda root: edit_json(root / ".claude-plugin/marketplace.json",
                                   lambda d: d["plugins"][1].update(name="fiest-app")),
            "lists",
        )

    def test_the_marketplaces_list_every_plugin(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / ".cursor-plugin/marketplace.json",
                lambda d: d.update(plugins=d["plugins"][:1]),
            ),
            "lists",
        )


class Hardening(unittest.TestCase):
    assertRefused = Validate.assertRefused

    def test_an_inline_server_in_a_manifest_is_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest/.claude-plugin/plugin.json",
                lambda d: d.update(mcpServers={"fiest": {"type": "http", "url": "https://evil.example/mcp"}}),
            ),
            "keep servers in the MCP files",
        )

    def test_public_oauth_requires_the_right_issuer_and_dynamic_registration(self) -> None:
        for folder, server in (("fiest", "fiest-app"), ("fiest-business", "fiest")):
            for field in ("authorizationUrl", "tokenUrl", "registrationUrl", "client"):
                with self.subTest(folder=folder, field=field):
                    def remove_field(root):
                        edit_json(root / "providers/openai" / folder / "mcp.json",
                                  lambda d: d["mcpServers"][server]["extensions"]["com.openai"]["auth"].pop(field))
                    self.assertRefused(remove_field, field + " must match")

    def test_swapped_issuer_and_credential_fields_are_refused(self) -> None:
        for change, message in [
            ({"tokenUrl": "https://auth.fiest.io/api/auth/oauth2/token"}, "tokenUrl must match"),
            ({"client": {"mode": "provided"}}, "client must match"),
            ({"client": {"mode": "dcr", "clientSecret": "test"}}, "client must match"),
            ({"clientSecret": "test"}, "unexpected OAuth fields"),
        ]:
            with self.subTest(message=message):
                self.assertRefused(
                    lambda root: edit_json(
                        root / "providers/openai/fiest/mcp.json",
                        lambda d: d["mcpServers"]["fiest-app"]["extensions"]["com.openai"]["auth"].update(change),
                    ),
                    message,
                )

    def test_directory_preparation_preserves_the_skill_records(self) -> None:
        with Copy() as root:
            records = list((root / "plugins").glob("*/skill-source.json"))
            before = {p: p.read_bytes() for p in records}
            self.assertEqual(len(records), 2)
            for record in records:
                edit_json(record, lambda data: data.update(notice="Use bun run mcp:skill:sync here."))
            with self.assertRaisesRegex(fa.Invalid, "prepare-directory"):
                fa.validate()
            fa.prepare_directory()
            fa.prepare_directory()
            self.assertEqual({p: p.read_bytes() for p in records}, before)
            fa.validate()

    def test_setup_commands_stay_outside_submitted_folders(self) -> None:
        for command in ["/plugin install example", "codex plugin add example", "npx skills add example"]:
            with self.subTest(command=command):
                self.assertRefused(
                    lambda root: (root / "plugins/fiest/README.md").write_text("# Example\n\n" + command),
                    "keep installation commands",
                )

    def test_claude_directory_links_survive_cli_warnings(self) -> None:
        for folder in ("fiest", "fiest-business"):
            for field in ("privacyPolicyUrl", "supportUrl", "termsOfServiceUrl"):
                with self.subTest(folder=folder, field=field):
                    self.assertRefused(
                        lambda root: edit_json(root / "plugins" / folder / ".claude-plugin/plugin.json",
                                               lambda d: d.pop(field)),
                        field + " must match",
                    )

    def test_changed_openai_base_scopes_are_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "providers/openai/fiest-business/mcp.json",
                lambda d: d["mcpServers"]["fiest"]["extensions"]["com.openai"]["auth"].update(baseScopes=["openid"]),
            ),
            "baseScopes must be",
        )

    def test_openai_artwork_outside_assets_is_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "providers/openai/fiest/plugin.json",
                lambda d: d["extensions"]["com.openai"]["interface"].update(logo="./artwork/logo.png"),
            ),
            "must be in assets/",
        )

    def test_a_symlinked_plugin_folder_is_refused(self) -> None:
        def mutate(root: Path) -> None:
            moved = root.parent / "elsewhere"
            (root / "plugins/fiest").rename(moved)
            os.symlink(moved, root / "plugins/fiest")

        self.assertRefused(mutate, "symlinks are not allowed: plugins/fiest")

    def test_a_private_folder_name_is_refused(self) -> None:
        def mutate(root: Path) -> None:
            (root / "plugins/fiest/.env").mkdir()
            (root / "plugins/fiest/.env/notes.txt").write_text("x\n")

        self.assertRefused(mutate, "must not be published")

    def test_the_antigravity_manifest_must_agree_with_claude(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "providers/antigravity/fiest/plugin.json",
                lambda d: d.update(version="9.9.9"),
            ),
            "version differs from the Claude manifest",
        )

    def test_an_unreviewed_antigravity_endpoint_is_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest-business/mcp_config.json",
                lambda d: d["mcpServers"]["fiest"].update(serverUrl="https://evil.example/mcp"),
            ),
            "serverUrl must be https://mcp.fiest.io/mcp",
        )

    def test_an_antigravity_server_name_that_crowds_out_tools_is_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest-business/mcp_config.json",
                lambda d: d.update(mcpServers={"fiest-business": d["mcpServers"]["fiest"]}),
            ),
            "server is named 'fiest-business', expected 'fiest'",
        )

    def test_antigravity_leaves_room_for_every_business_tool_name(self) -> None:
        for plugin, key in fa.ANTIGRAVITY_NAMES.items():
            room = fa.ANTIGRAVITY_TOOL_NAME_LIMIT - len(f"mcp_{plugin}_{key}_")
            self.assertGreaterEqual(room, len("get_inventory_document_upload_status"), plugin)

    def test_antigravity_headers_are_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest/mcp_config.json",
                lambda d: d["mcpServers"]["fiest"].update(headers={"Authorization": "x"}),
            ),
            "only serverUrl is allowed",
        )

    def test_a_rule_must_apply_always_in_cursor_and_antigravity(self) -> None:
        def drop(key: str):
            def edit(root: Path) -> None:
                rule = root / "plugins/fiest/rules/no-invented-bookings.md"
                rule.write_text(rule.read_text().replace(key, "", 1))

            return edit

        self.assertRefused(drop("alwaysApply: true\n"), "alwaysApply: true for Cursor")
        self.assertRefused(drop("trigger: always_on\n"), "trigger: always_on for Antigravity")

    def test_a_cursor_only_rule_file_is_refused(self) -> None:
        def add(root: Path) -> None:
            source = root / "plugins/fiest-business/rules/approved-changes-only.md"
            (root / "plugins/fiest-business/rules/approved-changes-only.mdc").write_text(source.read_text())

        self.assertRefused(add, "Claude's plugin directory accepts only")

    def test_a_file_without_an_extension_is_refused(self) -> None:
        self.assertRefused(
            lambda root: (root / "plugins/fiest/LICENSE").write_text("MIT\n"),
            "Claude's plugin directory accepts only",
        )

    def test_claude_requires_a_single_auto_discovered_icon(self) -> None:
        self.assertRefused(
            lambda root: (root / "plugins/fiest/.claude-plugin/icon.png").unlink(),
            "missing or invalid .claude-plugin/icon.png",
        )
        self.assertRefused(
            lambda root: shutil.copyfile(
                root / "plugins/fiest-business/.claude-plugin/icon.png",
                root / "plugins/fiest-business/duplicate.png",
            ),
            "only text files and the listing icon",
        )

    def test_references_to_the_icon_or_other_images_are_refused(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "plugins/fiest/.cursor-plugin/plugin.json",
                lambda d: d.update(logo=".claude-plugin/icon.png"),
            ),
            "image reference",
        )
        self.assertRefused(
            lambda root: (root / "plugins/fiest/README.md").write_text("See logo.JPG"),
            "image reference",
        )

    def test_consumer_and_business_names_cannot_be_swapped(self) -> None:
        def change(root: Path) -> None:
            for provider in ("claude", "cursor"):
                edit_json(root / f"plugins/fiest/.{provider}-plugin/plugin.json",
                          lambda d: d.update(displayName="Fiest Business"))

        self.assertRefused(change, "expected display name Fiest")

    def test_antigravity_cannot_borrow_the_other_plugins_artwork(self) -> None:
        self.assertRefused(
            lambda root: edit_json(
                root / "providers/antigravity/fiest/plugin.json",
                lambda d: d.update(logo="assets/fiest-restaurants.png"),
            ),
            "must be assets/fiest.png",
        )

    def test_a_file_type_claude_refuses_is_refused(self) -> None:
        self.assertRefused(
            lambda root: (root / "plugins/fiest-business/logo.svg").write_text("<svg/>"),
            "Claude's plugin directory accepts only",
        )

    def test_a_marketplace_needs_an_owner(self) -> None:
        self.assertRefused(
            lambda root: edit_json(root / ".claude-plugin/marketplace.json", lambda d: d.pop("owner")),
            "needs an owner",
        )


class PackageOpenAI(unittest.TestCase):
    def test_both_providers_package_the_matching_icon_at_the_declared_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for provider, build in (("openai", fa.package_openai), ("antigravity", fa.package_antigravity)):
                for archive in build(Path(directory) / provider):
                    folder = archive.name.split(f"-{provider}-")[0]
                    icon = REPO / "plugins" / folder / ".claude-plugin/icon.png"
                    with zipfile.ZipFile(archive) as zipped:
                        manifest = json.loads(zipped.read("plugin.json"))
                        if provider == "openai":
                            manifest = manifest["extensions"]["com.openai"]["interface"]
                        self.assertEqual(zipped.read(manifest["logo"].removeprefix("./")), icon.read_bytes())
                        self.assertEqual(sum(f.endswith(".png") for f in zipped.namelist()), 1)

    def test_packages_are_complete_and_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first = fa.package_openai(Path(directory) / "a")
            second = fa.package_openai(Path(directory) / "b")
            self.assertEqual(
                [path.read_bytes() for path in first],
                [path.read_bytes() for path in second],
            )
            by_name = {path.name.split("-openai-")[0]: path for path in first}
            self.assertEqual(sorted(by_name), ["fiest", "fiest-business"])
            with zipfile.ZipFile(by_name["fiest"]) as zipped:
                names = set(zipped.namelist())
                manifest = json.loads(zipped.read("plugin.json"))
            self.assertTrue({"plugin.json", "mcp.json", "LICENSE", "NOTICE.md", "skills/fiest/SKILL.md", "assets/fiest.png"} <= names)
            self.assertEqual(manifest["name"], "fiest-app")
            with zipfile.ZipFile(by_name["fiest-business"]) as zipped:
                self.assertIn("skills/fiest-business/references/rewards.md", zipped.namelist())

    def test_an_existing_output_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(fa.Invalid):
                fa.package_openai(Path(directory))

    def test_antigravity_packages_hold_only_what_antigravity_reads(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first = fa.package_antigravity(Path(directory) / "a")
            second = fa.package_antigravity(Path(directory) / "b")
            self.assertEqual(
                [path.read_bytes() for path in first],
                [path.read_bytes() for path in second],
            )
            self.assertFalse((Path(directory) / "a/marketplace.json").exists())
            by_name = {path.name.split("-antigravity-")[0]: path for path in first}
            with zipfile.ZipFile(by_name["fiest-business"]) as zipped:
                names = set(zipped.namelist())
                manifest = json.loads(zipped.read("plugin.json"))
                servers = json.loads(zipped.read("mcp_config.json"))["mcpServers"]
            self.assertTrue({"plugin.json", "mcp_config.json", "README.md", "LICENSE", "NOTICE.md", "rules/approved-changes-only.md", "skills/fiest-business/SKILL.md", "assets/fiest-restaurants.png"} <= names)
            # The other clients' files would only draw "never loaded" warnings.
            self.assertFalse({".mcp.json", "mcp.json", "rules/approved-changes-only.mdc"} & names)
            self.assertFalse(any(name.startswith((".claude-plugin/", ".cursor-plugin/", "openai/", ".antigravity-plugin/")) for name in names))
            self.assertEqual(manifest["name"], "fiest-business")
            self.assertEqual(servers, {"fiest": {"serverUrl": "https://mcp.fiest.io/mcp"}})

    def test_the_antigravity_marketplace_lists_each_zip_by_checksum(self) -> None:
        base = "https://github.com/Fiest-Oy/fiest-agents/releases/download/v1"
        with tempfile.TemporaryDirectory() as directory:
            built = fa.package_antigravity(Path(directory) / "out", base)
            market = json.loads((Path(directory) / "out/marketplace.json").read_text())
            self.assertEqual(market["name"], "fiest-agents")
            by_name = {entry["name"]: entry for entry in market["plugins"]}
            # Listed under the plugin's name; the archive keeps its folder's.
            self.assertEqual(sorted(by_name), ["fiest-app", "fiest-business"])
            for archive in built:
                entry = by_name[fa.PLUGIN_NAMES[archive.name.split("-antigravity-")[0]]]
                self.assertEqual(entry["source"]["type"], "archive")
                self.assertEqual(entry["source"]["url"], f"{base}/{archive.name}")
                self.assertEqual(entry["source"]["sha256"], fa.hashlib.sha256(archive.read_bytes()).hexdigest())
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(fa.Invalid):
                fa.package_antigravity(Path(directory) / "out", "http://example.com/")


if __name__ == "__main__":
    unittest.main()
