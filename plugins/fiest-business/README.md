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

## Install

**Claude Code:** add this repository as a marketplace, then install the plugin:

```text
/plugin marketplace add Fiest-Oy/fiest-agents
/plugin install fiest-business@fiest-agents
```

To try a checkout instead, run `claude --plugin-dir ./plugins/fiest-business`
from the repository root.

**Cursor:** install Fiest Business from the Cursor marketplace, or add this
repository as a team marketplace. The plugin reads `mcp.json` and
`rules/approved-changes-only.md`.

**Codex:** `codex plugin marketplace add Fiest-Oy/fiest-agents`, then
`codex plugin add fiest-business@fiest-agents`.

**Antigravity (Gemini):** build the package from a checkout
(`python3 scripts/fiest_agents.py package-antigravity --output dist/agy`), unzip
`fiest-business-antigravity-*.zip` and run `agy plugin install` on that folder, then sign
in under `/plugin`. It reads `.antigravity-plugin/plugin.json`, `mcp_config.json`
and `rules/approved-changes-only.md`.

**ChatGPT:** open [Fiest Business in ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6ac08d98f5f88191ade487a6338da8a8).

You need an existing Fiest account. Complete sign-in on Fiest's browser page,
choose a restaurant or organization you can access, and review the requested
permissions. Then try:

- "Explain what my Fiest connection can access."
- "Summarize last week's sales and refunds."
- "Help me prepare an inactive menu draft for review."

## Access, files and changes

Fiest checks your role, consent and enabled features on every request.
Installing the plugin grants no extra access. Keep passwords, tokens and
verification codes in the browser.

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
