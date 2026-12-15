# Repository design

Two plugins, each one self-contained folder under `plugins/`, listed by a
Claude and a Cursor marketplace at the root. Codex reads the Claude marketplace
as it is. The layout follows Blackbird's
`blackbird-plugin` (a marketplace repository whose plugin is one folder), so a
client installs a folder exactly as it is here and nothing is generated into it.

| Plugin folder | Display name | MCP server | OpenAI package name |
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
| `mcp_config.json`, `rules/*.md` | Antigravity reads these from its ZIP |
| `skills/<skill>/` | Every client; copied from Fiest Services |
| `skill-source.json` | Validation: the skill version and each file's hash as copied |
| `README.md`, `LICENSE.txt`, `NOTICE.md` | People (the packages carry the licence as `LICENSE`) |

OpenAI and Antigravity package manifests live under `providers/<provider>/<plugin>/`.
Both ZIP builds copy the single Claude icon to the corresponding path in
`assets/`. Claude discovers the icon automatically. Cursor's optional logo
field is omitted because another reference to an image inside the plugin
can disqualify the icon during Claude's directory review.

Each MCP configuration declares one server. OpenAI also requires the
authorization, token and registration URLs for that server and a dynamic
client. The package contains no credentials. Requesting the reviewed OAuth
scopes asks for consent and never grants a permission. Fiest's OAuth and its checks on every request stay authoritative.

The Claude directory shows `privacyPolicyUrl`, `supportUrl` and
`termsOfServiceUrl` from the plugin manifest. Its validator reports an
`UNKNOWN_KEY` warning for each because Claude Code ignores listing links
at runtime. Keep all three. Check the listing preview after validation.

## Validation

`scripts/fiest_agents.py validate` checks both marketplaces, installed names,
display names, versions, MCP endpoints and the artwork paths for both ZIPs.
Claude and clients reading its marketplace install Fiest as `dine-with-fiest`.
Cursor, Antigravity and the OpenAI ZIP keep `fiest-app`. The
restaurant plugin installs as `fiest-business` and displays as Fiest Business.
The validator checks the skill against `skill-source.json` byte for byte and
checks the shared Markdown rules for Cursor and Antigravity.

A plugin can contain Markdown, text, JSON, YAML and a single PNG at
`.claude-plugin/icon.png`. The validator rejects other images, image references
in text, symlinks, private files and files without extensions. Keep the licence
in `LICENSE.txt`. CI runs validation, tests and both ZIP builds without
credentials, uploads or publication.

Reviewer-only submission material (credentials, recordings, private review
notes) never enters this repository.
