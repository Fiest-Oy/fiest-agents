# Fiest agent plugins

AI assistant plugins from [Fiest Oy](https://fiest.io/), the Finnish company
behind Fiest restaurant POS, online ordering, rewards and the Fiest app. Each
plugin is one folder with everything a client installs: the MCP server, a skill,
a rule, manifests for Claude, Cursor, OpenAI and Antigravity, and its artwork.

| Plugin | For | MCP server | Skill |
| --- | --- | --- | --- |
| [Fiest Business](plugins/fiest-business/README.md) (`fiest-business`) | Restaurant owners, managers and staff | `https://mcp.fiest.io/mcp` | `fiest-business` 0.7.5 |
| [Fiest App](plugins/fiest/README.md) (`fiest-app`) | People who eat at Fiest restaurants | `https://app-mcp.fiest.io/mcp` | `fiest` 0.3.3 |

Fiest hosts both MCP servers, using Streamable HTTP and OAuth. You sign in with
your Fiest account, and Fiest checks your permissions on every request.
Installing a plugin grants no access and enables no feature.

## Install

**Claude Code:**

```text
/plugin marketplace add Fiest-Oy/fiest-agents
/plugin install fiest-business@fiest-agents
/plugin install fiest-app@fiest-agents
```

**Cursor:** install either plugin from the Cursor marketplace, or add this
repository as a team marketplace (`.cursor-plugin/marketplace.json`).

**Codex:**

```sh
codex plugin marketplace add Fiest-Oy/fiest-agents
codex plugin add fiest-business@fiest-agents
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
| `plugins/<name>/` | One complete plugin: `.claude-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.mcp.json` (Claude), `mcp.json` (Cursor), `mcp_config.json` (Antigravity), `skills/`, `rules/`, `assets/`, README, LICENSE.txt and NOTICE |
| `providers/openai/<name>/` | OpenAI package manifests. |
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
