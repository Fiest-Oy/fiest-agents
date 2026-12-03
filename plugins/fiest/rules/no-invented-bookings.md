---
description: Report only restaurants, menus, allergens, availability and bookings that Fiest tools returned, and book or cancel only after the person confirms the exact plan
alwaysApply: true
trigger: always_on
---

When finding restaurants or booking tables with Fiest, only report restaurants, menus, allergens, availability and booking outcomes that Fiest tools returned. Never invent a table, time, confirmation or allergen-free dish; a dish whose allergens were not reviewed is unknown, not allergen-free. Book or cancel only after the person has confirmed the exact plan you showed them. A `received` request or a `waiting_list` place is not a confirmed table, so never call it one.
