# Fiest

Fiest connects your AI assistant to your own Fiest account, the one you use in
the Fiest app. It includes Fiest's remote MCP server,
`https://app-mcp.fiest.io/mcp`, the `fiest-app-mcp` skill for finding
restaurants and booking tables, and a Cursor rule that never invents a table or
an allergen-free dish.

Use it to find restaurants that use Fiest and read their menus, prices, dietary
tags, allergens and opening hours. It can find and book a table, list or cancel
your own bookings, show your stamps and rewards, add a phone number to your
account (you type the texted code on a Fiest page, never in the chat), and, if
you allow it, suggest places from your taste profile. It cannot order, pay or redeem a reward; it gives you the link
for that in the Fiest app or on order.fiest.io.

Restaurant teams use the other plugin, [Fiest Business](../fiest-business/README.md).

## Private beta

Fiest is in private beta: only accounts on the beta list can connect. Any other
account is told it is not in the beta, and signing in again does not change that.

## Install

**Claude Code:** add this repository as a marketplace, then install the plugin:

```text
/plugin marketplace add Fiest-Oy/fiest-agents
/plugin install fiest@fiest-agents
```

To try a checkout instead, run `claude --plugin-dir ./plugins/fiest` from the
repository root.

**Cursor:** install Fiest from the Cursor marketplace, or add this repository as
a team marketplace. The plugin reads `mcp.json` and
`rules/no-invented-bookings.md`.

**Codex:** `codex plugin marketplace add Fiest-Oy/fiest-agents`, then
`codex plugin add fiest@fiest-agents`.

**Antigravity (Gemini):** build the package from a checkout
(`python3 scripts/fiest_agents.py package-antigravity --output dist/agy`), unzip
`fiest-antigravity-*.zip` and run `agy plugin install` on that folder, then sign
in under `/plugin`. It reads `.antigravity-plugin/plugin.json`, `mcp_config.json`
and `rules/no-invented-bookings.md`.

**ChatGPT and Claude.ai:** add `https://app-mcp.fiest.io/mcp` as a custom
connector until the directory listings are published.

Sign in with your Fiest account when prompted: Fiest's page opens in the
browser, and you approve the connection in the Fiest app or with a code sent to
your email or phone. Then try:

- "Which Fiest restaurants are open now near Kamppi?"
- "What vegan dishes can I eat at Fiest restaurants in Kallio?"
- "Find a table for two on Friday at 19."

## Access, bookings and allergens

Every request needs you signed in, and Fiest checks the permissions you approved
each time. Installing the plugin grants no access. Keep passwords and sign-in
codes in the browser or the Fiest app, never in chat. The one code you type in
a chat is the one Fiest texts when you ask your assistant to add your phone
number; it becomes your account's phone, which restaurants receive with your
bookings and orders, and never a way to sign in.
You can see and disconnect your connected assistants in the Fiest app under
Account → AI assistants.

The plugin contains instructions and configuration, with no local executable
code. Your assistant calls the hosted Fiest MCP server. Results can include your
bookings, rewards and visit history, and the name, email and phone a restaurant
receives with a booking. They never include the allergies or diets you saved in
the Fiest app: tell your assistant yourself when it matters.

Nothing is booked or cancelled until you say yes to the exact plan Fiest
prepared. A `received` booking is a request the restaurant still has to confirm,
and a `waiting_list` place is not a table. Allergens are what the restaurant
declared; a dish without reviewed allergens is unknown, not allergen-free, so
confirm with the restaurant.

## Help and license

- [Fiest](https://fiest.io)
- [Contact Fiest Oy](https://fiest.io/en/contact)
- [Privacy policy](https://fiest.io/en/privacy-policy)
- [Terms of service](https://fiest.io/en/consumer-terms)

The included instructions and manifests use the MIT license. Fiest names and
artwork remain reserved. See `LICENSE.txt` and `NOTICE.md` for scope.
