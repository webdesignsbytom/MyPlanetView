# Waiting on you

Decisions and checks only you can make. Nothing here blocks the build: each item says what the code does until you decide. When you've answered one, tell Claude and it moves the answer into the right doc and deletes it from here.


## 2. Draw about 575 more small islands?

These islands already work: a photo taken on Zanzibar is placed in Tanzania. But the map doesn't draw them, so you see sea where the island is. Examples: Euboea (Greece), Funen (Denmark), Lombok (Indonesia), Zanzibar.

- **Yes:** they appear on the map. The map file grows by about 69 KB, about 20 KB once compressed.
- **No:** they stay invisible but still work.

**Until then:** not drawn.

## 3. Business decisions still open

These were open in `docs/FEATURE-PLAN.md` ("Open decisions"). Each is set in code to a safe default, so nothing waits on them.

| Decision | Example | Until you decide |
| --- | --- | --- |
| **Affiliate and print partners** | Booking.com for hotels, GetYourGuide for tours, a photobook printer | The cards and the Travel Desk are built and show **example offers** in development (fictional "Example Stays", "Example Tours"… with example.com links, `server/prisma/seed/data/offers.example.json`). Once you join partners, put their links in a file of the same shape and import it on the admin offers page (or `npm run db:offers -- <file>`). Production has no offers until then, so no cards show. The print partner goes in the same file, with `"kind": "PRINTS"` and `"placements": ["PRINT"]` (see `example-prints`): it then shows under "Print or download". Until then that dialog says any photo printer takes the files. |
| **Friends challenges: invite by email too?** | Tom types Jo's address and Jo gets an email with the join link (as sharing a map does) | Link only (built 16 Nov): people copy the challenge's link and send it however they like. Email invites would add a template and the same daily caps as sharing. **29 Nov 2026, the user's idea instead:** a share dialog with chat apps, text, email, social sites and copy, and a ready-made message, "Tom challenges you to [challenge]: try and beat Tom on My Planet View" (HISTORY.md "Sharing links: one share dialog and link previews"). Email decided: from the sender's own email account, never sent by us. **Built 29 Nov 2026**, so nothing is waiting here: the row can go once you've seen it. |
| **VAT outside the UK** | A customer in France buys Business: EU VAT is due on that sale | **UK VAT decided (29 Nov 2026, the user):** a UK sole trader (not a limited company, 26 Dec 2026), not registered for UK VAT until turnover reaches the £90,000 threshold. **Still open:** EU sales. A business outside the EU selling online services to EU consumers owes EU VAT from the first sale (the EU's €10,000 threshold is for EU businesses only), filed through the EU's non-Union OSS scheme, or a merchant of record such as Paddle (about 5%) files it for you. What to do, when, and the questions for an accountant: [docs/business/VAT.md](business/VAT.md). Until then: Stripe, prices include VAT. |
| **The name** (7 Dec 2026) | "My Planet View" was a working name | **Decided 19 Dec 2026 (the user):** "My Planet View", at myplanetview.me, already the site's name and domain everywhere. Registering the domain, the handles and the trade mark are in [docs/todo.md](todo.md), so nothing is waiting here: the row can go once you've seen it. |
| **Prices in other currencies** (7 Dec 2026) | Business for someone in the US | Decided: our own round prices per currency, a picker on the Pricing page. To set: the amounts ([docs/JOBS.md](JOBS.md) job 5 suggests USD, EUR, CAD and AUD), and which currency the pre-built Pricing page shows first (suggested: US dollars). Until then: pounds. |

## 5. What a travel offer link tells the partner

When someone clicks an offer card or a Travel Desk offer **on a planned trip**, the link carries the trip's first stop and its dates, so the partner's page opens on the right search. Example: "Hotels in Japan" on the trip "Japan in spring" opens the partner's site at Tokyo, 1–14 April. That's what makes the offer useful, and the privacy policy says so. Nothing else is sent: no name, no map, no photos, and not the page the click came from.

- **Keep it:** as built.
- **Don't send the place and dates:** the links go to the partner's general page for that country.

**Until then:** the place and dates are sent.

## 6. Before launch (already in LAUNCH-CHECKLIST.md)

Listed here so nothing is missed. The details are in `docs/launch/LAUNCH-CHECKLIST.md`.

- The terms need payment wording (renewal, cancelling, refunds, extra maps, unpaid maps, complimentary memberships, and a promo code's free days: a card is taken and it renews as a paid plan after 60 days for a creator's code, 30 for a member's invite code, unless cancelled). Today they still say the site is free.
- Stripe: an account, products and prices, and the `STRIPE_*` keys. Gifts (21 Nov 2026) need no product of their own (the price is set in each Checkout), but the webhook must also send `charge.refunded`. Creators' payouts (9 Dec 2026) need `invoice.paid` as well.
- **"On this day" emails (21 Nov 2026):** they're on for everyone unless switched off, with an unsubscribe link and one-click header in each. As they're there to bring people back, UK law (PECR) may count them as marketing: worth a check with whoever reviews the terms (an opt-out at sign-up would settle it). They need Resend sending from your own verified domain, and the second Vercel cron (`vercel.json`, 08:00 UTC): Vercel's Hobby plan allows two.
- **"Welcome home" emails (23 Nov 2026):** the day after a trip ends, its map's owner is asked to share it, on for everyone unless switched off (its own switch and unsubscribe link). Like "On this day", PECR may count it as marketing: check it with the same reviewer. It runs in the same 08:00 cron, so it needs no extra one.
- **Try the Polarsteps import with a real download** (21 Nov 2026): Polarsteps doesn't document its download, so the importer follows what open-source readers of it found. Request yours (or a friend's) from Polarsteps' account settings, "Download my data", and bring it in on `/import`: check the trips, photos and stories arrive.
- The terms' new "Gifts" section (21 Nov 2026, version 1.2.0) is a draft of my choosing: a refund within 14 days if the gift hasn't been redeemed, no expiry, not exchangeable for cash. Review it with the rest of the payment terms.
- **Give a month, get a month (21 Nov 2026):** the terms' new "Invite a friend" section (version 1.3.0) is my draft: a friend's first month free, the member's month as Stripe credit (a month of their plan's monthly price) or a month of Business, once per friend, up to 12 a year, months earned by spam or made-up accounts taken back. Review it with the payment terms. The member's credit goes through Stripe's customer balance: no new webhook event or product is needed, but try one for real in test mode (a friend's trial running out into a paid month).
- **A map's "Home" (21 Nov 2026):** the statistics measure distances from it; until someone sets it in Settings it's a traveller's birth country, which is wrong for anyone living abroad. Nothing to decide unless you'd rather ask for it on the welcome page.
- The Pricing page's `soon` claims are each built, or removed. None is left: First Class's "extra map styles" gave way to every map's own design, free (21 Nov 2026).
- On your own computer, after this week's changes: `npm install` in `server/` and `client/`, then `npx prisma migrate dev` and `npm run db:reference` in `server/` (this also moves the Old City of Jerusalem and the Western Wall to Palestine). On a database loaded before 16 Nov, first run `UPDATE "landmark" SET "wikidataId"='Q42725548' WHERE "wikidataId"='Q4526'` (the Sundarbans moved to Bangladesh's own site).

