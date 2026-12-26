# Waiting on you

Decisions and checks only you can make. Nothing here blocks the build: each item says what the code does until you decide. When you've answered one, tell Claude and it moves the answer into the right doc and deletes it from here.

## 1. Decisions

Each has a default in the code until you decide.

- **Models for the 99 places with only one** ([images/src/models-hq/THIN-PLACES.md](../images/src/models-hq/THIN-PLACES.md), 24 Dec 2026): say which of the suggestions to build. (The 12 places with none, the poles, Antarctica and the 7 regions, are being built as models only, without landmark rows, as agreed on 24 Dec.)
- **Audit 2's last two defaults** (the photo links' 30 days and the share pictures were kept on 26 Dec 2026): (b) the house-rules colour check skips one design-lab file, `utils/designLab/shareCardDesigns.js`, because it draws on a canvas; (c) `overrides` in `server/package.json` lift two packages inside the Prisma CLI (`effect`, `mysql2`) to patched versions, to come out once Prisma ships its own fix. To talk through: you didn't follow these on 26 Dec. Until then, as built.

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
| **Friends challenges: invite by email too?** | Tom types Jo's address and Jo gets an email with the join link (as sharing a map does) | Link only (built 16 Nov): people copy the challenge's link and send it however they like. Email invites would add a template and the same daily caps as sharing. **29 Nov 2026, the user's idea instead:** a share dialog with chat apps, text, email, social sites and copy, and a ready-made message, "Tom challenges you to [challenge]: try and beat Tom on My Planet View" (HISTORY.md "Sharing links: one share dialog and link previews"). Email decided: from the sender's own email account, never sent by us. **Built 29 Nov 2026**, so nothing is waiting here: the row can go once you've seen it. |
| **VAT outside the UK** | A customer in France buys Business: EU VAT is due on that sale | **UK VAT decided (29 Nov 2026, the user):** a UK sole trader (not a limited company, 26 Dec 2026), not registered for UK VAT until turnover reaches the £90,000 threshold. **Still open:** EU sales. A business outside the EU selling online services to EU consumers owes EU VAT from the first sale (the EU's €10,000 threshold is for EU businesses only), filed through the EU's non-Union OSS scheme, or a merchant of record such as Paddle (about 5%) files it for you. What to do, when, and the questions for an accountant: [docs/business/VAT.md](business/VAT.md). Until then: Stripe, prices include VAT. |
| **The name** (7 Dec 2026) | "My Planet View" was a working name | **Decided 19 Dec 2026 (the user):** "My Planet View", at myplanetview.me, already the site's name and domain everywhere. Registering the domain, the handles and the trade mark are in [docs/launch/GO-LIVE.md](launch/GO-LIVE.md), so nothing is waiting here: the row can go once you've seen it. |
| **Prices in other currencies** (7 Dec 2026) | Business for someone in the US | Decided: our own round prices per currency, a picker on the Pricing page. To set: the amounts (job 5 suggested USD, EUR, CAD and AUD; HISTORY.md job 5), and which currency the pre-built Pricing page shows first (suggested: US dollars). Until then: pounds. |

## 4. Proofreading

- **The next 20 country guides:** United Kingdom, Belgium, Austria, Czechia, Poland, Hungary, Denmark, Norway, Sweden, Finland, Malta, Cyprus, India, Indonesia, South Korea, China, South Africa, Kenya, Brazil and Argentina. Read them in `npm run dev` at `/travel/<continent>/<name>` (each continent's page, such as `/travel/europe`, lists its guides) and say which pass. Their flagged facts were checked against sources on 26 Dec 2026 (docs/guides/FACT-CHECKS.md); Antarctica's new guide is a draft too.
- **The daily landmark game page's own words:** on the page for you to read (`/daily-landmark-game`). Until then, as written. (Tom Harrison's bio on About kept as built, 26 Dec 2026.)
- **The other 186 guides,** batch by batch (WAITING-ON-YOU.md section 1b), including the Israel and Palestine wording, read for neutrality.
- **Before those 186 are published:** Claude runs the festival photo search for them (`festival-photos.mjs` hasn't been run on them yet).

## 5. What a travel offer link tells the partner

When someone clicks an offer card or a Travel Desk offer **on a planned trip**, the link carries the trip's first stop and its dates, so the partner's page opens on the right search. Example: "Hotels in Japan" on the trip "Japan in spring" opens the partner's site at Tokyo, 1–14 April. That's what makes the offer useful, and the privacy policy says so. Nothing else is sent: no name, no map, no photos, and not the page the click came from.

- **Keep it:** as built.
- **Don't send the place and dates:** the links go to the partner's general page for that country.

**Until then:** the place and dates are sent.
