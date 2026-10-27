# Fiest agent skills and MCP plugins for restaurants

Agent skills and MCP plugins from [Fiest Oy](https://fiest.io/), the Finnish
company behind Fiest restaurant POS and management software. Fiest connects
point of sale, online and QR ordering, kitchen operations, menus and reporting.

Use these resources with an existing Fiest connection to review restaurant data
and prepare changes. Fiest checks your permissions and enabled features on every
request.

## What you can do with Fiest Business

The first skill, `fiest-mcp`, guides connected assistants through restaurant
reports and operational workflows:

- Summarize sales, VAT, accounting and refunds for a period, or compare locations
  you can access.
- Inspect orders, receipts, stock, menus and opening hours.
- Prepare menu drafts, schedules, campaigns, Surplus offers, tasks and opening
  hours for approval when those workflows are enabled.
- Work with stock or purchase imports, source documents and customer invoices
  when your connection permits it.

Example requests after connecting and selecting the intended restaurant:

> Explain what my Fiest connection can access.
>
> Show sales including and excluding VAT for 1 to 7 September 2026.
>
> Help me prepare an inactive menu draft for review.

## Connect to Fiest

1. Open [Fiest Business in ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6ac08d98f5f88191ade487a6338da8a8),
   or follow the [Fiest MCP setup guide](https://docs.fiest.io/mcp) for your client.
2. Sign in to your existing Fiest account in the browser, choose a restaurant or
   organization you can access, and review the requested permissions.
3. Ask what your connection can do before starting a report or proposing a change.

Fiest hosts its remote MCP server at `https://mcp.fiest.io/mcp` using Streamable
HTTP and OAuth. The hosted service supplies the tools; this repository supplies
skill instructions and provider packaging.

## Load the Claude plugin

The complete Claude plugin is in [plugins/fiest](plugins/fiest/README.md).
From the repository root, run:

```sh
claude --plugin-dir ./plugins/fiest
```

In Claude Code, run `/fiest:fiest-mcp`, or ask a restaurant question. Complete
Fiest sign-in in the browser when prompted. The plugin includes the same hosted
MCP endpoint as the existing Fiest connector.

The repository root and `providers/anthropic` are source folders. Load
`plugins/fiest`, which includes the skill, configuration, artwork and notices.

## Permissions and approvals

An existing Fiest account and the relevant restaurant or organization access are
required. Available tools depend on your current role, consent and enabled features.
Installing a skill grants no additional permissions and enables no server workflow.

Changes follow the approval mechanism shown by Fiest. Campaign and surplus
proposals require confirmation on the Fiest review page. Complete sign-in in the
browser; keep passwords, tokens and verification codes out of chat.

## Skill catalog

| Skill | Version | Purpose |
| --- | --- | --- |
| [fiest-mcp](skills/fiest-mcp/SKILL.md) | 0.5.2 | Restaurant reporting and reviewed menu, inventory, task, document and invoicing workflows |

The provider package version is `0.2.3`. Each provider listing updates through its
own review and publication process.

## Repository contents

| Path | Purpose |
| --- | --- |
| `skills/` | Shared instructions, focused references and synthetic examples |
| `providers/` | OpenAI and Anthropic manifests and package instructions |
| `plugins/fiest/` | Complete Claude plugin, generated from the shared sources |
| `assets/` | Shared artwork, subject to the brand reservation in `NOTICE.md` |
| `catalog.json` | Skills selected for the provider bundles |
| `scripts/` | Local bundle creation without publishing side effects |
| `docs/` | Architecture, company comparisons and release preparation |

Both provider bundles contain the same skill files.

## Build and validate

Python 3.11 or newer is sufficient; the build has no third-party dependencies.

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/build_packages.py --check-claude-plugin
python3 scripts/build_packages.py --output dist/review
```

Outputs include complete provider directories, ZIPs and checksums. The builder
refuses existing output directories, source symlinks, unexpected skill files and
MCP configuration beyond the reviewed public endpoint. CI has no release credentials
or publication job. It also checks every file in the committed Claude plugin
against the canonical sources.

After editing an Anthropic adapter or shared source, refresh the Claude plugin:

```sh
python3 scripts/build_packages.py --sync-claude-plugin
```

Commit the source changes and the generated plugin together. The sync command
refuses symlinks and unexpected files; it never deletes files. Use the
[release instructions](docs/releasing.md) for version changes and provider checks.

See [architecture](docs/architecture.md), [company comparisons](docs/research.md)
and [release preparation](docs/releasing.md).

## Fiest links

- [Fiest restaurant POS and management platform](https://fiest.io/)
- [Fiest documentation and help](https://docs.fiest.io/)
- [Partner API and OAuth for developers](https://docs.fiest.io/api)
- [Fiest MCP connection guide](https://docs.fiest.io/mcp)
- [Contact Fiest Oy](https://fiest.io/en/contact)

## License

Maintained by Fiest Oy. The [MIT license](LICENSE) applies to the material
identified in [NOTICE.md](NOTICE.md). Fiest names, logos and artwork remain
reserved. This includes no license to the hosted service or private application code.
