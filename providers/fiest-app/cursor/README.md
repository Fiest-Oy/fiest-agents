# Fiest for Cursor

Fiest connects Cursor to your own Fiest account, the one you use in the Fiest
app. It includes Fiest's remote MCP server, `https://app-mcp.fiest.io/mcp`, the
`fiest-app-mcp` skill for finding restaurants and booking tables, and one
always-applied rule: report only what Fiest returned, and book or cancel only
after you confirm the exact plan.

Use it to find restaurants that use Fiest and read their menus, prices, dietary
tags, allergens and opening hours. It can find and book a table, list or cancel
your own bookings, show your stamps and rewards, and suggest places from your
taste profile. It cannot order, pay or redeem a reward; it gives you the link
for that in the Fiest app or on order.fiest.io.

Restaurant staff use the separate Fiest Business plugin, `fiest`.

## Private beta

Fiest is in private beta: only accounts on the beta list can connect. Any other
account is told it is not in the beta, and signing in again does not change that.

## Install

Install **Fiest** from the Fiest marketplace in this repository
(`.cursor-plugin/marketplace.json`). Cursor loads `mcp.json`, the skill and the
rule. Sign in with your Fiest account when prompted: Fiest's page opens in the
browser, and you approve the connection in the Fiest app or with a code sent to
your email or phone.

Try asking:

- "Which Fiest restaurants are open now near Kamppi?"
- "I have a milk allergy. What can I eat at Fiest restaurants in Kallio?"
- "Find a table for two on Friday at 19."

## Access, bookings and allergens

Every request needs you signed in, and Fiest checks the permissions you approved
each time. Installing the plugin grants no access. Keep passwords and codes in
the browser or the Fiest app, never in chat.

The plugin contains instructions and configuration, with no local executable
code. Cursor calls the hosted Fiest MCP server. Results can include your
bookings, rewards and visit history, and the name, email and phone a restaurant
receives with a booking.

Nothing is booked or cancelled until you say yes to the exact plan Fiest
prepared. A `received` booking is a request the restaurant still has to confirm,
and a `waiting_list` place is not a table. Allergens are what the restaurant
declared; a dish without reviewed allergens is unknown, not allergen-free, so
confirm with the restaurant.

## Help and license

- [Fiest](https://fiest.io)
- [Contact Fiest Oy](https://fiest.io/en/contact)
- [Privacy policy](https://fiest.io/en/privacy-policy)
- [Terms of service](https://fiest.io/en/terms-of-service)

The included instructions and manifests use the MIT license. Fiest names and
artwork remain reserved. See the plugin's `LICENSE` and `NOTICE.md` for scope.
