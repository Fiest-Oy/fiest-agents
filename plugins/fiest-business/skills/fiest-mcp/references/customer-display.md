# Customer display photos and videos

The customer display is the guest-facing screen at the till, and the browser
web displays paired to the restaurant. Between sales it plays the idle
slideshow; the payment screen has one item of its own.

## Workflow

1. `get_display_media` lists the slideshow in order (shown and hidden
   items, each with its `mediaId` and `position`), the payment screen item,
   `maxMediaItems` and the welcome message. Reading needs only the restaurant.
2. Propose one change in plain words: which item, what happens to it, and
   that guests will see it. Ask when the choice is theirs.
3. After explicit approval, call the matching tool with `confirmed=true` and
   one new UUID `idempotencyKey`:
   - `add_display_media`: a public https URL of the photo or video
     file itself, `usage` idle (last in the slideshow) or success (replaces
     the payment screen item). Photos up to 15 MB, GIFs 25 MB, videos 75 MB;
     a video plays at most its first 30 seconds, without sound.
   - `remove_display_media`: deletes one item for good.
   - `set_display_media_visibility`: hides or shows one slideshow
     item; a hidden item keeps its place and still counts toward the limit.
   - `reorder_display_media`: every idle `mediaId` exactly once,
     first to last.
   - `set_display_idle_message`: the welcome message (at most 40
     characters) and whether it shows.
4. Read the display again. Tills and web displays update within a minute.

Changes need the separate `fiest.displays.write` consent and an owner, admin
or manager with the Settings page. Never pass a link that needs a sign-in, a
private file link or a page that only shows the file: Fiest downloads the URL
itself and only from public addresses. `tooManyMedia` means the slideshow is
full; `mediaNotFound` means the read is stale.
