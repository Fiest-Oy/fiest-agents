# Repository design

Two plugins, each one self-contained folder under `plugins/`, listed by a
Claude and a Cursor marketplace at the root. Codex reads the Claude marketplace
as it is. The layout follows Blackbird's
`blackbird-plugin` (a marketplace repository whose plugin is one folder), so a
client installs a folder exactly as it is here and nothing is generated into it.

| Plugin | Display name | MCP server | OpenAI package name |
| --- | --- | --- | --- |
| `fiest-business` | Fiest Business | `https://mcp.fiest.io/mcp` | `fiest` |
| `fiest` | Fiest | `https://app-mcp.fiest.io/mcp` | `fiest-app` |

The OpenAI packages keep the names they were prepared under. The live Fiest
Business listing was uploaded as `fiest`, with an MCP server of the same name,
and OpenAI keeps that mapping; rename it only as a deliberate listing update.
Users see the display names.

## A plugin folder

| Path | Read by |
| --- | --- |
| `.claude-plugin/plugin.json`, `.claude-plugin/icon.png`, `.mcp.json` | Claude Code and the Claude plugin directory |
| `.cursor-plugin/plugin.json`, `mcp.json`, `rules/*.md` | Cursor (the same rule files as Antigravity) |
| `.antigravity-plugin/plugin.json`, `mcp_config.json`, `rules/*.md` | Antigravity, Google's agent with Gemini: `package-antigravity` puts the manifest and `mcp_config.json` at the ZIP root with the `.md` rules, skills, artwork and notices, and nothing for the other clients, as Google's own plugins are served |
| `skills/<skill>/` | Every client; copied from Fiest Services |
| `skill-source.json` | Validation: the skill version and each file's hash as copied |
| `assets/` | Each manifest's icon or logo |
| `README.md`, `LICENSE.txt`, `NOTICE.md` | People (the packages carry the licence as `LICENSE`) |

OpenAI manifests live in `providers/openai/<plugin>/`, outside the folders scanned by Claude.
Claude’s directory rejected the OpenAI MCP configuration when it was inside the plugin folder.
`package-openai` combines these manifests with the plugin’s assets, skills and notices.

The MCP configurations hold one server each, with only the reviewed URL: no
headers, tokens, commands or environment. The OpenAI configuration requests the
reviewed OAuth scopes; requesting them asks for consent and never grants a
permission. Fiest's OAuth and its checks on every request stay authoritative.

## Validation

`scripts/fiest_agents.py validate` checks that the marketplaces list exactly the
folders in `plugins/`; that each plugin's Claude, Cursor and OpenAI manifests
agree on name, version, description and display name, and so does the
Antigravity manifest; that every MCP file points at that plugin's reviewed
endpoint; that artwork exists; that the rules and the skill have frontmatter;
that each rule is one `.md` file both Cursor (`alwaysApply: true`) and
Antigravity (`trigger: always_on`) read; and that the skill matches
`skill-source.json` byte for byte. It refuses symlinks and files such as
`.env`, keys, `AGENTS.md` or `CLAUDE.md` inside a plugin, and any file type
Claude's plugin directory refuses from an organization it has not verified:
only Markdown, text (the skill's CSV examples included), JSON, YAML and PNG,
JPEG, GIF, WebP or ICO images may ship. A file without an extension is
refused, so each plugin's licence is `LICENSE.txt`, and Claude's listing icon
is `.claude-plugin/icon.png`. On 2 December 2026 it refused Fiest Business for its
Cursor `.mdc` rule. CI runs it, the tests and both packagings,
without credentials, uploads or publication.

Reviewer-only submission material (credentials, recordings, private review
notes) never enters this repository.
