# Fiest Rewards

Examples: “How is our loyalty program doing?”, “Chart member visits per week”,
“Which pizzas earn stamps?”, “Make the coffee card 8 stamps”, “Did my change go
through?”, “How many unused lunch passes are out there?”

Rewards tools need a restaurant owner or admin, Fiest Rewards switched on and
the separately approved Rewards permission. Figures are aggregates and never
identify a customer.

On a Management connection, figures cover a whole organization, and
`get_rewards_setup` reads one restaurant at a time (`organizationId` and
`restaurantId` from `get_management_context`). Card changes cannot be proposed
there: they need the restaurant's own connection.

## Figures

Call `get_rewards_stats` with `from` and `to` as Helsinki calendar days, both
included, up to 366 days. Quote the figures as returned. Per restaurant it has:

- members now, joined and left in the period, and how they joined;
- paid member visits at the till and in the app, member spend and its share of
  all sales (VAT included);
- `returning`: members who had visited before, their visits and spend, and the
  median days between visits;
- `stampCards`: stamps given and free items redeemed per card, plus members
  collecting now, free items earned but not yet used, and `progress`: members
  by stamps held (the first number holds 1 stamp, the last has a free item
  ready), which answers who is close to a free item;
- `prepaid`: prepaid cards (sarjakortit) sold and their euros, uses redeemed,
  passes expired, and the uses customers still hold now with their value;
- welcome gifts, points rewards, invitations, discount codes, Surplus sales and
  the item offers that ran (listed, not measured).

A figure that is absent was not reported; never show it as zero. `comparison`
holds the previous period of the same length, so say what changed. For one
calendar month against the month before, read each month.

For Management, pass one `organizationId` from `get_management_context` when
the connection has several organizations. Omitting `restaurantIds` reads every
restaurant of that organization in the grant (at most 100) and adds totals,
which can count one person at several restaurants. Restaurants in
`unavailableRestaurantIds` have Rewards off or no owner/admin access there:
report them as unavailable, never as zero.

## Charts and trends

One call returns the trend in `series.points`: one point per day for periods up
to 92 days and one per month beyond, each with `newMembers`, `memberVisits`,
`memberSpendEuros`, `stampsIssued` (stamps given on every card) and
`rewardsRedeemed` for the restaurants read together. Draw the chart from those
points with the client's own chart, artifact or file tools. Do not call once
per day or week.

- Weeks: add the daily points into Monday-to-Sunday weeks and say when the
  first or last week is partial.
- A year by month: start on the first day of a month, so no point is a part
  month, and end on today or a month's last day.
- Label money as euros including VAT and days as Helsinki days. A point without
  `memberSpendEuros` or `stampsIssued` was not reported; leave a gap, not a
  zero.
- For one restaurant's trend on a Management connection, read that restaurant
  alone.

## How cards are set up

`get_rewards_setup` returns the program, each stamp and prepaid card with its
status (active, draft or paused), what it counts (`whatCounts`: categories and
items, which both earn stamps and can be given free) and its rules. Answer
setup questions from it and never guess. Pass `search` to find menu items by
name for a card to add. The setup has no figures; use `get_rewards_stats` for
those.

## Change a card

1. Read `get_rewards_setup` and find the card. Ask which card when the request
   could mean several.
2. Call `propose_rewards_change` with that card's id, a new UUID `requestId`,
   only the fields that change and null for the rest. It can change the name,
   the free item, stamps needed, the earn rule, the per-order cap, the free
   item's highest value, a prepaid card's uses, price and validity, and what
   the card counts. Take coverage refs from the read, never invented ones.
3. Show what would change and send the returned `reviewUrl`. The owner applies
   it in Fiest under Rewards → Stamp cards within 24 hours. A proposal changes
   nothing, and a yes in chat cannot apply it.
4. A refused change returns a rule: explain it in one sentence and offer a fix.
   After a timeout, retry with the same `requestId`.

Creating, pausing, publishing or archiving a card, its look, the joining bonus
and stamp expiry are done on the Rewards page. Say so and give the link.

## Did a change go through?

Read `get_rewards_setup` again. `proposals` lists those waiting and those
decided in the last 7 days: `pending` and not expired is still waiting,
`applied` means the owner saved it (confirm from the card itself), and
`dismissed` or expired changed nothing, so offer to prepare it again.

## Offers for members

Discounts for members, weekday offers and multi-buy deals are item offers:
read [campaigns](campaigns.md).
