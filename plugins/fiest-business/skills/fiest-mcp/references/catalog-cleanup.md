# Catalog cleanup

For tedious menu housekeeping across the whole catalog: names written many
ways, one product sold in several sizes as separate items, and duplicates.
Every change keeps each item's ID, so old orders and per-item reports follow
the item.

## Workflow

1. `find_catalog_naming_issues` lists likely duplicates (best seller first),
   size series that could become a variant family, mixed size formats and
   family members whose names drifted. It cannot see duplicates that differ in
   words ("Coke" and "Coca-Cola"): read `find_menu_items` for those.
2. Propose a change set to the person in plain words: which names, which
   families, which duplicate to keep. Ask when a choice is theirs (the
   restaurant's naming style, decimal comma or point, which item to keep).
3. `preview_catalog_cleanup` with that change set. Show every line, every
   blocker and every warning. Blockers must be resolved first: end a running
   offer, take an item out of its family, split a change that names one item
   twice.
4. When the person changes anything, preview again: only the newest
   `planHash` can be applied.
5. After explicit approval of the shown preview, `apply_catalog_cleanup` with
   the identical change set, the unchanged `planHash`, `confirmed=true` and one
   new UUID `idempotencyKey`. Changes reach tills and online ordering at once.
6. `staleState` means the catalog changed since the preview: preview again and
   show what is different before asking again.

## What each change does

- **Rename**: the item's one name, everywhere it is sold. Renaming a variant
  member makes the name the person's own (`manual`).
- **Variant group**: existing separate items become one family with a picker on
  the till. Each keeps its price, allergens, options and stock tracking.
  Members are named family name + value unless given a name. On each menu the
  family sits in one category.
- **Family update**: renaming a family renames its automatically named
  members; hand-set names stay unless `autoNameMembers` is set (the preview
  flags each one it would replace).
- **Merge**: keep one item. It takes each duplicate's place on menus where it
  is missing, and combos, kitchen routing, till favourites, layout tiles and
  stamp cards move to it. Duplicates are retired, never deleted, and their
  sales count under the kept item.

- **Settings**: visible, listed online, dine-in only, kitchen display, food
  or drink, for many items at once. Only the fields that change are written.
- **Prices**: exact prices in cents, VAT included; work out a percentage or
  rounding yourself and show the person the resulting list. Without a menu the
  item's own price changes and menus with their own price keep it; with a menu
  only that menu's price changes. Open-price items and family members whose
  price follows the family's reference size cannot be priced here.
- **Move**: an item's category, on every menu it is on.
- **Category rename and merge**: a merge moves every item of the retired
  categories into the kept one and takes the retired ones off the menus.
- **Option groups**: attach a group (every option in it) to many items, or
  detach it; group ids are in `find_catalog_naming_issues` (optionGroups). A
  required group means the till asks for a choice on those items.
- **Allergens**: each item's full declaration from the 14 EU groups, with
  which cereals contain gluten and which nuts. Fiest refuses incomplete
  declarations and contradictions with the item's diet markings. Saved
  unreviewed: set `reviewed` only when the person says they checked them,
  and Fiest records the review under their name. Never guess allergens from
  a dish name; ask the person or use what they gave you.
- **Origins**: hand-entered meat origins (country codes or EU/non-EU) and the
  attestation that a dish has no meat whose origin must be shown. Origins
  from stock items stay and are filled in by Fiest.
- **Stock links**: the stock item one sale uses and the amount in its base
  unit (ml, g or pieces), from `get_inventory_status`; or stop tracking.
  A new link carries the stock item's meat origin to the dish; the preview
  shows the dish's origins as they will be, and a review may be lost.
- Show the person each allergen change with its cereals and nuts, and each
  origin change with its entries (ingredient and countries), as the preview
  lists them.
- A move (or a merge, or grouping a family) that would change an item's
  regulated class is refused: the class decides alcohol and VAT. The person
  sets the item's own class in Fiest first or picks another category.

The person can undo by hand afterwards: rename in the menu editor, ungroup a
family, or restore a merged item from the kept item's actions.

## Undo

Every applied cleanup can be undone while nothing it changed has been edited
since. `apply_catalog_cleanup` returns an `actionId`; `list_catalog_cleanups`
lists recent cleanups and whether each can still be undone.

1. `preview_catalog_cleanup_undo` with the `actionId` shows what goes back,
   notes, and conflicts (anything edited since). Show all of it.
2. After explicit approval, `undo_catalog_cleanup` with the unchanged
   `undoHash`, `confirmed=true` and a new UUID `idempotencyKey`.

Undo is refused while there are conflicts: it never overwrites later work.
The person can change those items back by hand in Fiest instead. Variant
families the cleanup created are removed and their items stay; merged
duplicates come back on their menus, while the favourites, layout tiles,
combos and stamp cards a merge moved stay with the kept item.

Guards: one cleanup changes at most 250 items, and more than three items
ending with the same new name is refused. Split big cleanups into smaller
ones the person can review.
