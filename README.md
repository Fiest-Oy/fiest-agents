# Fiest agent skills and MCP plugins for restaurants and diners

Agent skills and MCP plugins from [Fiest Oy](https://fiest.io/), the Finnish
company behind Fiest restaurant POS and management software. Fiest connects
point of sale, online and QR ordering, kitchen operations, menus and reporting.

There are two packages, one per hosted MCP server:

| Package | For | MCP server | Skill |
| --- | --- | --- | --- |
| **Fiest Business** (`fiest`) | Restaurant owners, managers and staff | `https://mcp.fiest.io/mcp` | `fiest-mcp` |
| **Fiest** (`fiest-app`) | People who eat at Fiest restaurants, with their Fiest app account | `https://app-mcp.fiest.io/mcp` | `fiest-app-mcp` |

Use them with a Fiest connection to review restaurant data and prepare changes,
or to find restaurants and book tables. Fiest checks your permissions on every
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

## Connect to Fiest Business

1. Open [Fiest Business in ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6ac08d98f5f88191ade487a6338da8a8),
   or follow the [Fiest MCP setup guide](https://docs.fiest.io/mcp) for your client.
2. Sign in to your existing Fiest account in the browser, choose a restaurant or
   organization you can access, and review the requested permissions.
3. Ask what your connection can do before starting a report or proposing a change.

Fiest hosts its remote MCP server at `https://mcp.fiest.io/mcp` using Streamable
HTTP and OAuth. The hosted service supplies the tools; this repository supplies
skill instructions and provider packaging.

## Fiest for people who eat out

The second skill, `fiest-app-mcp`, is for people who eat at restaurants that use
Fiest. They sign in with their own Fiest account, the one in the Fiest app:

- Find restaurants that use Fiest, and read their menus, prices, dietary tags,
  allergens, opening hours and rewards.
- Find a table and book it, and list or cancel their own bookings.
- See their own stamps, rewards and passes, and get suggestions from their taste
  profile.

It cannot order, pay or redeem a reward; it gives the link to the Fiest app or
order.fiest.io for that. Booking and cancelling need the person's explicit yes to
the exact plan the server prepared, and a `received` request or a `waiting_list`
place is not a confirmed table.

> Which Fiest restaurants are open now near Kamppi?
>
> I have a milk allergy. What can I eat at Fiest restaurants in Kallio?
>
> Find a table for two on Friday at 19.

Fiest hosts this server at `https://app-mcp.fiest.io/mcp`, separate from Fiest
Business, using Streamable HTTP and OAuth. It requests the consumer scopes for
rewards, bookings (read and write), dining history and staying connected.

**Private beta.** Every request needs the person signed in, and only accounts on
the beta list can connect. The client finds Fiest's sign-in from the server's
first `401` answer (OAuth with dynamic client registration and PKCE); the person
approves the connection in the Fiest app or with a code sent to their email or
phone. An account outside the beta is told so, and signing in again does not
change that.

## Load the Claude plugins

The complete Claude plugins are [plugins/fiest](plugins/fiest/README.md) for
restaurants and [plugins/fiest-app](plugins/fiest-app/README.md) for diners. From
the repository root, run one of:

```sh
claude --plugin-dir ./plugins/fiest
claude --plugin-dir ./plugins/fiest-app
```

In Claude Code, run `/fiest:fiest-mcp` or `/fiest-app:fiest-app-mcp`, or ask a
question. Complete Fiest sign-in in the browser when prompted. Each plugin
includes its hosted MCP endpoint; their server names differ (`fiest` and
`fiest-app`), so both can be loaded at once.

The repository root and `providers/` are source folders. Load a folder under
`plugins/`, which includes the skill, configuration, artwork and notices.

## Cursor marketplace

The repository is also a Cursor marketplace: `.cursor-plugin/marketplace.json`
lists **Fiest Business** (`fiest`) and **Fiest** (`fiest-app`) from `cursor/`.
Each Cursor plugin has its MCP server URL in `mcp.json` (no headers or keys), its
skill, its artwork and one always-applied rule:

- Fiest Business: write tools only after explicit approval of the shown proposal,
  and never a guessed restaurant or organization.
- Fiest: report only restaurants, menus, allergens, availability and bookings that
  Fiest tools returned, and book or cancel only after the person confirms the
  exact plan.

The marketplace is not published or submitted anywhere; installing from it needs
access to this repository.

## Permissions and approvals

An existing Fiest account is required: for Fiest Business, access to the relevant
restaurant or organization; for Fiest, an account in the private beta. Available
tools depend on your current role, consent and enabled features. Installing a
skill or plugin grants no access and enables no server workflow.

Changes follow the approval mechanism shown by Fiest. Campaign and surplus
proposals require confirmation on the Fiest review page; a booking or
cancellation requires the person's confirmation of the exact plan. Complete
sign-in in the browser or the Fiest app; keep passwords, tokens and verification
codes out of chat.

## Skill catalog

| Skill | Version | Package | Purpose |
| --- | --- | --- | --- |
| [fiest-mcp](skills/fiest-mcp/SKILL.md) | 0.5.2 | `fiest` 0.2.3 | Restaurant reporting and reviewed menu, inventory, task, document and invoicing workflows |
| [fiest-app-mcp](skills/fiest-app-mcp/SKILL.md) | 0.1.0 | `fiest-app` 0.1.0 | Restaurant search, menus and allergens, confirmed table booking, own rewards and suggestions |

Each provider listing updates through its own review and publication process.
`fiest-app` has no provider listing yet.

## Repository contents

| Path | Purpose |
| --- | --- |
| `skills/` | Shared instructions, focused references and synthetic examples |
| `providers/` | OpenAI, Anthropic and Cursor manifests for Fiest Business; `providers/fiest-app/` holds the same for Fiest |
| `plugins/` | Complete Claude plugins, generated from the shared sources |
| `cursor/` | Complete Cursor plugins, generated from the shared sources |
| `.cursor-plugin/marketplace.json` | The Cursor marketplace listing both Cursor plugins |
| `assets/` | Shared artwork, subject to the brand reservation in `NOTICE.md` |
| `catalog.json` | The packages and the skills each one bundles |
| `skill-source.*.json` | What fiest-services last copied into `skills/` |
| `scripts/` | Local bundle creation without publishing side effects |
| `docs/` | Architecture, company comparisons and release preparation |

Every provider bundle of a package contains the same skill files.

## Build and validate

Python 3.11 or newer is sufficient; the build has no third-party dependencies.

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/build_packages.py --check-plugins
python3 scripts/build_packages.py --output dist/review
```

Outputs include complete OpenAI, Anthropic and Cursor directories for both
packages, ZIPs and checksums. The builder refuses existing output directories,
source symlinks, unexpected skill files and MCP configuration beyond each
package's reviewed public endpoint. CI has no release credentials or publication
job. It also checks every file in the committed Claude and Cursor plugins against
the canonical sources, and the Cursor marketplace against Cursor's plugin template
rules.

After editing an adapter or shared source, refresh the generated plugins:

```sh
python3 scripts/build_packages.py --sync-plugins
```

Commit the source changes and the generated plugins together. The sync command
refuses symlinks and unexpected files; it never deletes files. The older
`--sync-claude-plugin` and `--check-claude-plugin` names still work and cover the
same folders. Use the [release instructions](docs/releasing.md) for version
changes and provider checks.

The skills are written in fiest-services, beside the tools they describe, and
copied here with `bun run mcp:skill:sync -- --agents-root <this checkout>` there;
do not edit `skills/` here by hand.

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
