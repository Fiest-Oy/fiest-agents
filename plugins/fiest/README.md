# Fiest

Fiest connects your AI assistant to your own Fiest account, the one you use in
the Fiest app. It includes Fiest's remote MCP server,
`https://app-mcp.fiest.io/mcp`, the `fiest` skill for finding
restaurants and booking tables, and a Cursor rule that never invents a table or
an allergen-free dish.

Use it to find restaurants that use Fiest and read their menus, prices, dietary
tags, allergens and opening hours. It can find and book a table, list or cancel
your own bookings, show your stamps and rewards, add a phone number to your
account (you type the texted code on a Fiest page, never in the chat), and, if
you allow it, suggest places from your taste profile. It cannot order, pay or redeem a reward; it gives you the link
for that in the Fiest app or on order.fiest.io.

Restaurant teams use the other plugin, [Fiest Business](../fiest-business/README.md).

## Who can connect

Anyone with a Fiest account can connect: the account you use in the Fiest app.

## Connecting your account

Sign in with your Fiest account when prompted: Fiest's page opens in the
browser, and you approve the connection in the Fiest app or with a code sent to
your email or phone. Then try:

- "Which Fiest restaurants are open now near Kamppi?"
- "What vegan dishes can I eat at Fiest restaurants in Kallio?"
- "Find a table for two on Friday at 19."

## Meta Muse

Fiest is not in Muse's connector directory yet; Fiest plans to submit it. Until
it is listed, ask Muse in a chat to create a custom connector for
`https://app-mcp.fiest.io/mcp`, and sign in on Fiest's page. Meta does not
review custom connectors. To use the skill, copy its `SKILL.md` into the chat. The
[repository README](https://github.com/Fiest-Oy/fiest-agents#install) has the
steps and limits.

## Access, bookings and allergens

Fiest checks your permissions on every request. Keep sign-in and phone
verification codes out of chat. If you add a phone number, enter the code on
Fiest’s verification page. The number becomes your account phone number and
is shared with restaurants when you book or order.
You can see and disconnect your connected assistants in the Fiest app under
Profile → AI assistants → Connections.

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
