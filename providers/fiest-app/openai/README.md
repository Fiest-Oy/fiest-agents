# Fiest for OpenAI clients

This is an adapter source. From the repository root, build a complete bundle with
`python3 scripts/build_packages.py --output dist/review`. The generated directory
includes interface metadata, transport, the `fiest-app-mcp` skill, artwork and
the license notice.

The transport requests Fiest's consumer scopes: rewards, bookings (read and
write), dining history and staying connected. Requesting them asks for consent;
each person still approves the connection, and only private beta accounts can
connect. This preparation creates no OpenAI listing.
