# Fiest agent plugins

AI assistant plugins from [Fiest Oy](https://fiest.io/), the Finnish company
behind Fiest restaurant POS, online ordering, rewards and the Fiest app. Each
plugin folder contains its MCP configuration, skill, rule, Claude and Cursor
manifests and listing icon. The ZIP builds use separate provider manifests.

| Plugin | For | MCP server | Skill |
| --- | --- | --- | --- |
| [Fiest Business](plugins/fiest-business/README.md) (`fiest-business`) | Restaurant owners, managers and staff | `https://mcp.fiest.io/mcp` | `fiest-business` 0.7.5 |
| [Fiest](plugins/fiest/README.md) (`dine-with-fiest`) | People who eat at Fiest restaurants | `https://app-mcp.fiest.io/mcp` | `fiest` 0.3.3 |

Fiest hosts both MCP servers, using Streamable HTTP and OAuth. You sign in with
your Fiest account, and Fiest checks your permissions on every request.
Installing a plugin grants no access and enables no feature.

## Install

**Claude Code:**

```text
/plugin marketplace add Fiest-Oy/fiest-agents
/plugin install fiest-business@fiest-agents
/plugin install dine-with-fiest@fiest-agents
```

For a local Claude Code checkout, use `claude --plugin-dir ./plugins/fiest` or
`claude --plugin-dir ./plugins/fiest-business`.

**Cursor:** install either plugin from the Cursor marketplace, or add this
repository as a team marketplace (`.cursor-plugin/marketplace.json`).

**Codex:**

```sh
codex plugin marketplace add Fiest-Oy/fiest-agents
codex plugin add fiest-business@fiest-agents
codex plugin add dine-with-fiest@fiest-agents
```

**Antigravity (Gemini):** from a checkout, build the package and install its
folder, then sign in under `/plugin` in Antigravity:

```sh
python3 scripts/fiest_agents.py package-antigravity --output dist/agy
unzip -q dist/agy/fiest-business-antigravity-*.zip -d dist/agy/fiest-business
agy plugin install dist/agy/fiest-business
```

**Skills only, in any agent** ([skills.sh](https://skills.sh/fiest-oy/fiest-agents)):

```sh
npx skills add fiest-oy/fiest-agents
```

This installs the two skills without the MCP servers; connect the server in
your AI app as well.

**ChatGPT:** [Fiest Business](https://chatgpt.com/plugins/plugin_asdk_app_6ac08d98f5f88191ade487a6338da8a8)
is in the ChatGPT plugin directory. Fiest is in OpenAI's review; until it is
listed, add `https://app-mcp.fiest.io/mcp` as a custom connector.

**Meta Muse:** neither server is in Muse's connector directory yet. Fiest plans
to submit both through the
[Muse Connector Platform](https://platform.muse.ai/). Until they are listed, ask
[Muse](https://muse.ai/) in a chat to create a
[custom connector](https://www.meta.com/help/superintelligence/1687253048996149/),
for example:

```text
Create a custom connector named Fiest Business for the remote MCP server
https://mcp.fiest.io/mcp. It uses Streamable HTTP and OAuth.
```

For Fiest, use the name `Fiest` and `https://app-mcp.fiest.io/mcp`. Sign in only
on Fiest's own page. Meta does not review custom connectors, and its help page
does not say which MCP servers they support, so setup may not work for every
account.

Muse's own [skills](https://www.meta.com/help/superintelligence/2797651547267109/)
are built in by Meta, which has no official store for adding others, and the
`npx skills` command above does not install into Muse. To use a Fiest skill,
copy its `SKILL.md` into a Muse chat and ask Muse to follow it:
[Fiest Business](plugins/fiest-business/skills/fiest-business/SKILL.md) or
[Fiest](plugins/fiest/skills/fiest/SKILL.md), also shown on
[skills.sh](https://skills.sh/fiest-oy/fiest-agents). The Fiest Business skill
links to files in its `references/` folder; copy the ones your task needs too.

## What they can do

**Fiest Business** summarizes sales, VAT, accounting and refunds, inspects
orders, receipts, stock, menus and opening hours, and prepares menu drafts,
schedules, campaigns, Surplus offers, tasks and invoices for your approval.

**Fiest** finds restaurants that use Fiest, reads their menus, allergens and
hours, finds and books tables, lists or cancels your own bookings, shows your
stamps and rewards, and suggests places from your taste profile. It cannot order
or pay; it links to the Fiest app or order.fiest.io for that.

Both change things only after you approve the exact change they show you. Keep
passwords, tokens and verification codes in the browser or the Fiest app, never
in chat.

## Repository

| Path | What it is |
| --- | --- |
| `plugins/<name>/` | `.claude-plugin/`, `.cursor-plugin/`, `.mcp.json` (Claude), `mcp.json` (Cursor), `mcp_config.json` (Antigravity), `skills/`, `rules/`, README, LICENSE.txt and NOTICE |
| `providers/openai/<name>/`, `providers/antigravity/<name>/` | Package manifests for the ZIP builds |
| `plugins/<name>/skill-source.json` | Which Fiest Services skill version was copied in, with each file's hash |
| `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json` | The marketplaces listing both plugins |
| `skills.sh.json` | The section titles on the [skills.sh page](https://skills.sh/fiest-oy/fiest-agents); display only |
| `scripts/fiest_agents.py` | Validation and the OpenAI and Antigravity packages; standard library only |
| `docs/` | [Architecture](docs/architecture.md), [adding a plugin](docs/add-a-plugin.md), [releasing](docs/releasing.md) and [comparable repositories](docs/research.md) |

```sh
python3 scripts/fiest_agents.py validate
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/fiest_agents.py package-openai --output dist/review
python3 scripts/fiest_agents.py package-antigravity --output dist/agy
```

The skills are written in Fiest Services, next to the MCP tools they describe,
and copied here by its sync. Never edit `plugins/*/skills/` here; validation
fails if they differ from `skill-source.json`.

## Fiest links

- [Fiest](https://fiest.io/) and [documentation](https://docs.fiest.io/)
- [Fiest MCP setup](https://docs.fiest.io/mcp)
- [Partner API and OAuth for developers](https://docs.fiest.io/api)
- [Contact Fiest Oy](https://fiest.io/en/contact)

## License

Maintained by Fiest Oy. The [MIT license](LICENSE) applies to the material
identified in [NOTICE.md](NOTICE.md). Fiest names, logos and artwork remain
reserved. This includes no license to the hosted service or private application
code.
