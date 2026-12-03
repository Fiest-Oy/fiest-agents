# Item offers

Examples: “Give coffee 15% off tomorrow from 14:00 to 16:00”, “Members get 20%
off desserts every Monday”, “Buy one pizza, get one free this weekend”, “Pause
the lunch offer”, “End that offer”, or “Link the promotion to the signboard task”.

1. Campaign tools need a restaurant owner/admin connection and the enabled
   campaign workflow; call them directly and check connection capabilities only
   when one is missing or refused. A Management connection can read one
   restaurant's offers (`organizationId` and `restaurantId` from
   `get_management_context`) but cannot propose: say so, and that proposals
   need the restaurant's own connection or Management's built-in Ask Fiest.
   Never work around a denied grant.
2. Read `read_item_campaigns`. It lists running, scheduled and paused offers
   and the latest ended ones; `endedNotListed` counts older ended offers. Use returned item/campaign/task IDs and versions,
   not guessed IDs or a permanent menu-price edit. Ask which item when ambiguous.
3. Ask only for missing material terms: the item or category, the deal and
   when it runs. The read's `offerKinds` lists what this connection can
   prepare: a percentage off one item for a period of at most 31 days and,
   when listed, multi-buy deals ("buy one, get one free"), buy X get Y, and
   dish price offers that lower dishes or whole categories by a percentage,
   by euros or to a fixed price. When the read says `weekdayOffers` is true,
   an offer may repeat on chosen weekdays and hours with no end date, be for
   everyone or members only, and run in the app and online or also at the
   till. Follow the tool's own description for the exact fields. Use returned
   currentTime and timeZone. Money fields ending in Cents are EUR cents; use
   offerPriceCents for the quoted offer price.
4. For edits, copy every unchanged field from the fresh campaign, including its
   taskId. For ending, use its current version. An expired or ended campaign is
   not editable. Use effectiveStatus rather than inferring activity from the
   stored status alone.
5. Link only existing returned tasks. Task lookup/linking requires
   `fiest.tasks.read` as well as campaign access. Use the separate reviewed tasks
   workflow to create a task, then reread and link it. A task never activates an offer.
6. Call `propose_item_campaign_change` with a UUID requestId retained for exact
   retries. Show the restaurant, item, original/offer price, percentage, local
   period, linked task and expiry. Send the returned reviewUrl. The offer is still
   unchanged until a human confirms on the review page.
7. After confirmation, reread to report the actual scheduled/active/ended state.
   A verbal yes or `confirmed: true` is not a campaign approval. There is no MCP
   confirm/apply tool. Pending proposals also include review links for resuming later.
8. On a timeout, reread pending proposals and reuse the exact request ID/content
   for reconciliation. Never generate a replacement because the outcome is unknown.

Pausing and resuming an offer also go through a reviewed proposal. An offer
that runs only at the till is created in Fiest; it can be read, paused, resumed
and ended here. First-visit bonuses belong to the Rewards program, not to
offers. Do not invent a kind the read's `offerKinds` does not list, or
stacking; alcohol keeps its menu price under every offer.
