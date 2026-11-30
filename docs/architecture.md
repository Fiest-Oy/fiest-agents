# Repository design

The repository holds a shared skill catalog and provider configurations for two
packages, one per hosted Fiest MCP server:

| Package | Server key | Endpoint | Skill | Sources |
| --- | --- | --- | --- | --- |
| Fiest Business, for restaurant teams | `fiest` | `https://mcp.fiest.io/mcp` | `fiest-mcp` | `providers/openai`, `providers/anthropic`, `providers/cursor` |
| Fiest, for people who eat at Fiest restaurants | `fiest-app` | `https://app-mcp.fiest.io/mcp` | `fiest-app-mcp` | `providers/fiest-app/openai`, `providers/fiest-app/anthropic`, `providers/fiest-app/cursor` |

`catalog.json` lists the packages, their versions and the skill folders each one
ships. The builder holds each package's reviewed endpoint, OAuth scopes and
artwork, and refuses a catalog that lists any other package. A package's name is
also its MCP server key and its plugin folder name, so both plugins can be
installed side by side.

`skills/<name>/SKILL.md` is each skill's entry point. Focused references load only
for the relevant workflow. Examples use synthetic data and require fresh authorized
identifiers before real operations. The skills are written in fiest-services,
beside the tools they describe, and copied here byte for byte with
`bun run mcp:skill:sync -- --agents-root <fiest-agents checkout>` there. That sync
also writes `skill-source.json` (for `fiest-mcp`) or `skill-source.<skill>.json`
with the copied files' hashes, which the checks here compare with `skills/`.

The provider folders hold client metadata and transport configuration. Every
bundle of a package contains identical skill bytes. OAuth and current Fiest
checks remain authoritative. Transport configuration has no tokens, headers,
local commands or environment overrides. The OpenAI adapters explicitly request
the reviewed OAuth scopes and preserve existing client registration: Fiest
Business its restaurant scopes, and Fiest the consumer scopes
`fiest.consumer.rewards.read`, `fiest.consumer.bookings.read`,
`fiest.consumer.bookings.write`, `fiest.consumer.history.read` and
`offline_access`, with `offline_access` on every request. Those declarations
request consent; they never grant permissions or bypass restaurant setup or the
consumer private beta.

The consumer server requires sign-in on every request. A client learns how from
its `401` answer: `WWW-Authenticate` names the protected-resource metadata, and
the client registers itself dynamically and signs the person in with PKCE. Only
accounts on the private beta list can connect.

Reviewer-only submission metadata and recordings are excluded from this snapshot.
The OpenAI adapters retain their public interface metadata; actual provider
submission can supply review material separately.

## Generated plugin folders

`plugins/fiest/` and `plugins/fiest-app/` are the complete Claude plugins;
`plugins/fiest/` is also the permanent directory submission path. `cursor/fiest/`
and `cursor/fiest-app/` are the complete Cursor plugins, listed by the Cursor
marketplace `.cursor-plugin/marketplace.json` (owner Fiest Oy). Each contains
regular files copied from the canonical skill, the provider adapter, artwork and
license notices. A Cursor plugin also carries `mcp.json` with the server URL only,
`assets/logo.svg`, and one always-applied rule from its adapter's `rules/`.

Do not edit those copies. Run `python3 scripts/build_packages.py --sync-plugins`
after changing their sources. Tests and CI compare the complete file inventory
and bytes, rejecting missing, changed or unexpected files, folders and symlinks.
The same check holds the marketplace to Cursor's plugin template rules: kebab-case
names that match each `plugin.json`, one entry per catalog package, sources under
`cursor/`, manifest paths that exist inside the plugin, a `description` in every
rule and a `name` and `description` in every skill.

The repository root and the provider folders are not complete plugins. Load a
Claude plugin with `claude --plugin-dir ./plugins/fiest` or
`claude --plugin-dir ./plugins/fiest-app` from the repository root. No Claude
marketplace manifest or install command is required for this local loading path
or an Anthropic directory submission.

The complete generated ZIPs remain release artifacts under ignored `dist/`.
Released provider artifacts remain unchanged. Build a new version for later
skill or adapter updates rather than replacing an earlier release's ZIP.

CI validates and builds without credentials, databases, deployments or uploads.
Before the first public release, inspect the final snapshot, its history and its
generated artifacts. See [releasing](releasing.md) for the preparation and
publication boundaries.
