# Waiting on you

Decisions and checks only you can make. Nothing here blocks the build: each item says what the code does until you decide. When you've answered one, tell Claude and it moves the answer into the right doc and deletes it from here.

## 1. Decisions

Each has a default in the code until you decide.

- **Models for the 99 places with only one** ([images/src/models-hq/THIN-PLACES.md](../images/src/models-hq/THIN-PLACES.md), 24 Dec 2026): say which of the suggestions to build. (The 12 places with none, the poles, Antarctica and the 7 regions, are being built as models only, without landmark rows, as agreed on 24 Dec.)

## 2. Draw about 575 more small islands?

These islands already work: a photo taken on Zanzibar is placed in Tanzania. But the map doesn't draw them, so you see sea where the island is. Examples: Euboea (Greece), Funen (Denmark), Lombok (Indonesia), Zanzibar.

- **Yes:** they appear on the map. The map file grows by about 69 KB, about 20 KB once compressed.
- **No:** they stay invisible but still work.

**Until then:** not drawn.

## 3. Business decisions still open

These were open in `docs/FEATURE-PLAN.md` ("Open decisions"). Each is set in code to a safe default, so nothing waits on them.

| Decision | Example | Until you decide |
| --- | --- | --- |
| **Affiliate and print partners** | Booking.com for hotels, GetYourGuide for tours, a photobook printer | The cards and the Travel Desk are built and show **example offers** in development (fictional "Example Stays", "Example Tours"… with example.com links, `server/prisma/seed/data/offers.example.json`). Once you join partners, put their links in a file of the same shape and import it on the admin offers page (or `npm run db:offers -- <file>`). Production has no offers until then, so the partner spots stay empty, and a free member's galleries show our own cards instead (the plans, the shop and gifts, the games, a part of the map not yet tried; kept and widened 26 Dec 2026, [business/ADS-AND-AFFILIATES.md](business/ADS-AND-AFFILIATES.md) section 1). The print partner goes in the same file, with `"kind": "PRINTS"` and `"placements": ["PRINT"]` (see `example-prints`): it then shows under "Print or download". Until then that dialog says any photo printer takes the files. |
