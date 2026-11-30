# Fiest Business for Cursor

Fiest Business connects Cursor to the Fiest restaurant or organization you choose.
It includes Fiest's remote MCP server, `https://mcp.fiest.io/mcp`, the `fiest-mcp`
skill for reports and restaurant workflows, and one always-applied rule: changes
only after your explicit approval, and never a guessed restaurant or organization.

Use it to review sales, orders, refunds, receipts, stock and opening hours. When
your connection allows changes, it can help with menus, schedules, tasks,
inventory imports, documents and customer invoices. Campaign and Surplus tools
prepare proposals for confirmation on the Fiest review page.

## Install

Install **Fiest Business** from the Fiest marketplace in this repository
(`.cursor-plugin/marketplace.json`). Cursor loads `mcp.json`, the skill and the
rule. You need an existing Fiest account. Complete sign-in on Fiest's browser
page, choose a restaurant or organization you can access, and review the
requested permissions.

Try asking:

- "Explain what my Fiest connection can access."
- "Summarize last week's sales and refunds."
- "Help me prepare an inactive menu draft for review."

## Access, files and changes

Fiest checks your role, consent and enabled features on every request. Installing
the plugin grants no extra access. Keep passwords, tokens and verification codes
in the browser.

The plugin contains instructions and configuration, with no local executable
code. Cursor calls the hosted Fiest MCP server. Results can include business
records and customer details from receipts or invoices. Some file workflows use
temporary upload or download links returned by Fiest; keep private links out of
shared notes and logs.

## Help and license

- [Fiest MCP setup](https://docs.fiest.io/mcp)
- [Contact Fiest Oy](https://fiest.io/en/contact)
- [Privacy policy](https://fiest.io/en/privacy-policy)
- [Terms of service](https://fiest.io/en/terms-of-service)

The included instructions and manifests use the MIT license. Fiest names and
artwork remain reserved. See the plugin's `LICENSE` and `NOTICE.md` for scope.
