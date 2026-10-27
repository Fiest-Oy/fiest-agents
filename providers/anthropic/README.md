# Fiest Business for Claude

Fiest Business connects Claude to the Fiest restaurant or organization you choose.
It includes Fiest's remote MCP server, `https://mcp.fiest.io/mcp`, and the
`fiest-mcp` skill for reports and restaurant workflows.

Use it to review sales, orders, refunds, receipts, stock and opening hours. When
your connection allows changes, it can help with menus, schedules, tasks,
inventory imports, documents and customer invoices. Campaign and Surplus tools
prepare proposals for confirmation on the Fiest review page.

## Load in Claude Code

Open `plugins/fiest/` in a checkout of Fiest Agents, or extract the complete
Anthropic bundle. From that plugin folder, run:

```sh
claude --plugin-dir .
```

Run `/fiest:fiest-mcp`, or ask Claude to review your restaurant's sales. You need
an existing Fiest account. Complete sign-in on Fiest's browser page, choose a
restaurant or organization you can access, and review the requested permissions.

Try asking:

- "Explain what my Fiest connection can access."
- "Summarize last week's sales and refunds."
- "Help me prepare an inactive menu draft for review."

## Access, files and changes

Fiest checks your role, consent and enabled features on every request. Installing
the plugin grants no extra access. Keep passwords, tokens and verification codes
in the browser.

The plugin contains instructions and configuration, with no local executable
code. Claude calls the hosted Fiest MCP server. Results can include business
records and customer details from receipts or invoices. Some file workflows use
temporary upload or download links returned by Fiest; keep private links out of
shared notes and logs.

Review the exact target and proposed change before approving it. Campaign and
Surplus proposals require confirmation on the Fiest review page; approval in chat
does not apply them. For retries, follow the skill's instructions and reuse an
idempotency key only for the identical request.

## Help and license

- [Fiest MCP setup](https://docs.fiest.io/mcp)
- [Fiest for developers](https://docs.fiest.io/api)
- [Contact Fiest Oy](https://fiest.io/en/contact)
- [Privacy policy](https://fiest.io/en/privacy-policy)
- [Terms of service](https://fiest.io/en/terms-of-service)

The included instructions and manifests use the MIT license. Fiest names and
artwork remain reserved. See the plugin's `LICENSE` and `NOTICE.md` for scope.
