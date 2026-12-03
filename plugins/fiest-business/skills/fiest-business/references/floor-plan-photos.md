# Floor plan from photos

The person shares photos or a video of a dining room or terrace, or a photo
of their old POS's floor screen, and wants it as a Fiest floor plan. You do the seeing; Fiest does the drawing; the person
accepts the result in Fiest's floor plan editor. Nothing is saved until they
press Accept there.

## Workflow

1. `read_floor_plan_for_photos`: the current floors (name, Map or Tiles,
   spacing, table count, table numbers, seats), the restaurant's `brand`
   (its brand colours, table colours and whether it has a logo) and Fiest's
   reading guide.
   Follow the guide. The current floors are a count check only: if the photos
   show fewer tables than a floor has, say so; never add tables to match.
2. Ask where each photo was taken (from the door, from the bar, from the
   back wall) unless it is obvious. The plan is seen from above with the
   camera at its front edge: `back` is the far wall, `left` the camera's left.
3. Read the room as sections: a name, one of nine areas, `tables`, `booths`
   or `bar`, rows `across` (left to right, back row first) or `down` (back to
   front, left row first), each table's seats and shape, a bar's stools, and
   whether it is outside. Use `null` for an empty spot in a row. Put what the
   photos do not show in `notVisible`. Where the images show table names (a
   POS screen's "11.3"), give each table its `name` (at most 12 characters).
   Where the restaurant's logo is painted on the floor, add a section of kind
   `logo` (rows empty, stools `null`) where it stands; Fiest paints the
   restaurant's own logo there. Your working notes (`photos`, `tables`, a
   table `id`) may stay in the reading; Fiest ignores them.
4. `preview_floor_plan_from_photos` with the reading and one to three views
   (`turns` 0–3 quarter turns clockwise, `layoutStyle` `tiles` or `map`,
   `tileGap` 0 none, 6 small, 12 large). It returns one PNG per view and a
   summary (tables, sections, stools, warnings). Show the images. Offer up to
   three views to choose from, for example the orientation staff see from
   the till, Tiles against Map, or tighter spacing.
   A view may carry an optional `look`: `floorColor`, `tableColor` and
   `logoColor`, each `#rrggbb` or `null` (Fiest's default; the logo keeps its
   own colours). When the person wants the floor in their colours (a green
   floor with yellow tables), offer their `brand.brandColors` or the colours
   the images show. On a coloured floor the table colour becomes the
   restaurant's free-table colour when they save. The look may also set the
   section titles: `labelColor` (`#rrggbb`) and `labelSize` (`small`,
   `medium` or `large`); without them titles stay readable on the floor and
   fit their box. The person can change any title's colour and size in the
   editor afterwards.
5. The person says what is wrong ("the bar is on the left", "there are two
   more tables by the window"). Change the reading and preview again. Do not
   guess a fix they did not ask for.
6. When they are happy, ask for the space's name (Terrace, Dining room) and
   call `propose_floor_plan_from_photos` with the reading, the chosen view,
   the name and one new UUID `requestId`. Reuse the `requestId` only to retry
   the identical proposal; the same one returns the same proposal
   (`replayed: true`).
7. Send the returned `reviewUrl`. It opens the floor plan editor with the new
   space in the AI review, to accept, reject or keep editing with Fiest's own
   assistant. A proposal never changes or removes an existing space and
   expires after seven days.

## Access and refusals

Reading and previewing need the restaurant read permission; proposing needs
the separate `fiest.floorplan.propose` consent. All three need an owner,
admin or manager on the restaurant's own connection; a Management connection
is refused. Refusals: `invalidReading` (the reading does not fit the format),
`emptyReading` (no tables or stools), `tooManyTables` (over 200 tables and
stools: check for double counting or split the room into separate spaces),
`proposalLimit` (20 proposals already wait: the person accepts or rejects
earlier ones first).
