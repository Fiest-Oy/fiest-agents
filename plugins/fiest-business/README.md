# Fiest Business

Fiest Business connects your AI assistant to the Fiest restaurant or
organization you choose. It includes Fiest's remote MCP server,
`https://mcp.fiest.io/mcp`, the `fiest-business` skill for reports and
restaurant workflows, and a Cursor rule that keeps changes to what you approved.

Use it to review sales, orders, refunds, receipts, stock and opening hours. When
your connection allows changes, it can help with menus, schedules, tasks,
inventory imports, documents and customer invoices. Campaign, Surplus and
floor plan tools prepare proposals for confirmation on the Fiest review page; a
floor plan starts from photos or a video of your dining room.

People who eat at Fiest restaurants use the other plugin, [Fiest](../fiest/README.md).

## Connecting your account

You need an existing Fiest account. Complete sign-in on Fiest's browser page,
choose a restaurant or organization you can access, and review the requested
permissions. Then try:

- "Explain what my Fiest connection can access."
- "Summarize last week's sales and refunds."
- "Help me prepare an inactive menu draft for review."

## Meta Muse

Fiest Business is not in Muse's connector directory yet; Fiest plans to submit
it. Until it is listed, ask Muse in a chat to create a custom connector for
`https://mcp.fiest.io/mcp`, and sign in on Fiest's page. Meta does not review
custom connectors. To use the skill, copy its `SKILL.md` into the chat, with any
`references/` files your task needs. The
[repository README](https://github.com/Fiest-Oy/fiest-agents#install) has the
steps and limits.

## Access, files and changes

Fiest checks your role, consent and enabled features on every request.
Keep passwords, tokens and verification codes in the browser.

The plugin contains instructions and configuration, with no local executable
code. Your assistant calls the hosted Fiest MCP server. Results can include
business records and customer details from receipts or invoices. Some file
workflows use temporary upload or download links returned by Fiest; keep
private links out of shared notes and logs.

Review the exact target and proposed change before approving it. Campaign and
Surplus proposals require confirmation on the Fiest review page; approval in
chat does not apply them. For retries, follow the skill's instructions and reuse
an idempotency key only for the identical request.

## Help and license

- [Fiest MCP setup](https://docs.fiest.io/mcp)
- [Fiest for developers](https://docs.fiest.io/api)
- [Contact Fiest Oy](https://fiest.io/en/contact)
- [Privacy policy](https://fiest.io/en/privacy-policy)
- [Terms of service](https://fiest.io/en/terms-of-service)

The included instructions and manifests use the MIT license. Fiest names and
artwork remain reserved. See `LICENSE.txt` and `NOTICE.md` for scope.
