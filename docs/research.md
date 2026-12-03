# Comparable company repositories

Reviewed on 24 October 2026. These first-party sources informed the design; their
implementation files were not copied.

| Company | Repository | Observed pattern | Fiest application |
| --- | --- | --- | --- |
| Cloudflare | [cloudflare/skills](https://github.com/cloudflare/skills) | Shared skills, client plugin metadata and MCP configuration | One skill catalog and thin adapters |
| Stripe | [stripe/ai](https://github.com/stripe/ai) | General AI home with SDKs, MCP guidance, skills and provider packaging | A broad company repository that can grow beyond skills |
| Sentry | [getsentry/sentry-for-ai](https://github.com/getsentry/sentry-for-ai) | Canonical sources generate client-specific distribution repositories | Build distributions from one source and separate publication |
| Anthropic | [anthropics/skills](https://github.com/anthropics/skills) | Self-contained skill folders, templates, specification and plugin discovery | Focused, independently understandable skills |
| Blackbird | [blackbird-labs-inc/blackbird-plugin](https://github.com/blackbird-labs-inc/blackbird-plugin) | A marketplace repository: each plugin one self-contained folder (manifest, MCP config, skill, rule, logo), listed by a root marketplace file | Two Fiest plugins, one folder each, listed by Claude and Cursor marketplaces (30 November 2026) |

Fiest starts with shared sources and provider adapters. Separate generated
distribution repositories remain an option if a client needs a specific repository
root. Claude and Cursor install the complete folders under `plugins/` in this repository.

Anthropic describes different licenses for some skills. No upstream license is
assumed to apply to Fiest; use the separately approved Fiest MIT notice and brand
reservation.

## README comparison, 25 October 2026

Reviewed the current first-party READMEs below for structure and clarity. Square
is a POS comparison; Stripe, Cloudflare and Sentry are company resource catalogs.
Their wording and implementation files were not copied.

| Source | Useful README pattern | Applied to Fiest |
| --- | --- | --- |
| [Square MCP server](https://github.com/square/square-mcp-server) | Separates the recommended hosted OAuth connection from local source setup | Put the existing Fiest connection path before bundle-building instructions |
| [Stripe AI](https://github.com/stripe/ai) | Introduces the product relationship, remote MCP endpoint and client entry points | Name Fiest Oy and link fiest.io, the live connection and the setup guide |
| [Cloudflare Skills](https://github.com/cloudflare/skills) | Identifies the platform, provides setup paths and summarizes the skill catalog | Use a descriptive title, a practical connection section and a linked skill catalog |
| [Sentry for AI](https://github.com/getsentry/sentry-for-ai) | Gives concrete tasks and prompts while explaining the source/distribution boundary | Add restaurant examples and distinguish skill sources from the hosted service |

The product description is grounded in [Fiest's own website](https://fiest.io/):
restaurant POS, online and QR ordering, kitchen operations, menus and reporting.
