# To do

1. Add a pet to the passport?
2. Guess a visitor's currency from their country (by address), not their time zone.
3. Build a link-in-bio address: `myplanetview.me/@name` for a map shared by link.
6. Join the print shop to the map: the map's poster as a print, printed postcards, a photo ordered from the map. When you say.
8. **(Claude)** After the promo photos, put the map's own country colours back: `node scripts/swap-country-colours.mjs classic` in `client/` (the site wears "promo", 05f, only for the photos; 23 Dec 2026, the user: "we dont want it on the site for real yet").

## Plans

### 2. The visitor's currency from their country (job 5)

The plans, extra maps, gifts, offers, emails and the print shop are in five currencies (19 Dec 2026; HISTORY.md job 5). Left: the visitor's country from their address, a better first guess than the time zone: Vercel's `x-vercel-ip-country`, which works since the API went onto its own domain (26 Dec 2026). EU VAT, which decides whether the euro prices include it, is a going-live step.

**Tests:** an end-to-end run with the `currency` fixture set to `USD` (Pricing, the account page, the upgrade dialog and the shop in dollars), and the country guess's own tests.

### 3. A link-in-bio address (job 9)

- **The address:** `myplanetview.me/@name` is a map's share link under a chosen name, for Instagram and TikTok bios.
- **The table:** `PublicHandle` (`handle` unique, `mapId`, `userId`).
- **The rules:** 3 to 30 letters, digits, dots and underscores; reserved words refused; one per map; the map's link access must be on, or the address finds nothing; a name given up is free again after 30 days.
- **Looking it up:** `GET /api/handles/:handle` answers as the share link does, rate limited like share codes.
- **The page:** the shared page, with the "Make your own map" tag and its own link preview.

**Tests:** the rules as unit tests; server integration for a name taken, a reserved word, and link access off (404); end to end, set a name and open `/@name`.

### 4. Emails that keep people, and pause instead of cancel (job 13)

The plan is [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md) (7 Dec 2026, the user: "we need a doc with email plan to get people to stay"): the first fortnight of a new account; the trial's emails; members' monthly note, "your map misses you" and the year's summary before a yearly renewal; leaving: a page offering a pause or yearly before the cancel, one question why, and a "come back" email 30 days after. **Pause instead of cancel is agreed** (the user, 7 Dec 2026). Its "What to build" and order are this job's. Waits on the consent question the "On this day" emails share (the legal review).

**Tests:** client unit for the switches and the leaving page; server unit and integration for each email's "not sent if" rule and its claim, the lists' unsubscribe links, and the pause; end to end, pause instead of cancel in mock mode.

### 5. Reviews on Trustpilot (job 18)

Decided 9 Dec 2026 (the user): "we need to be set up on trustpilot for reviews". The business profile is set up (26 Dec 2026, [business/PROFILES.md](business/PROFILES.md)).

- **Asking, the same for everyone:** every paying member is asked at the same point, never only the ones who seem happy (Trustpilot's rules; UK law, the DMCC Act 2024, bans fake reviews and undisclosed rewards, so a review never earns a free month or a discount).
  - A month after a member's first payment, one email with a "Review us on Trustpilot" button: one of job 13's emails, with its own switch and unsubscribe link, sent once.
  - A "Review us on Trustpilot" link on the account page for anyone signed in.
  - Our own email with Trustpilot's plain review link, so no member's address goes to Trustpilot. If Trustpilot ever sends its own invitations, the privacy policy needs a line first.
- **Showing them:** "What members say" takes reviews: each one chosen goes in `client/src/utils/data/membersSayData.js`, linked to the review, with Trustpilot's rating and the month it was read. A plain "Read our reviews on Trustpilot" link on the Pricing page and in the footer once there are some. No Trustpilot widget (a script from another site: the CSP, the cookie consent and ad blockers), and no review markup for search (the SEO playbook's M4).
- **Answering:** a reply to every review, good or bad, from Trustpilot's dashboard, with its email alerts on.
- **Analytics:** a click on the review link is counted, nothing else.

**Tests:** client unit for the account page's link, and the Pricing page's and footer's link showing only once it's set; server unit and integration for the review email's rule (once, a month after the first payment, never when switched off or unsubscribed); end to end, the account page's link in mock mode.

### 6. The print shop joined to the map (job 20)

The plan is [business/PRINT-SHOP.md](business/PRINT-SHOP.md). The store on its own pages was built 11 Dec 2026 (HISTORY.md "Job 20, the print shop's own pages"; docs/API.md "The print shop"): `/shop`, a product's page, the buyer's orders and `/admin/shop`, priced from Printful's quote, paid through Stripe's Checkout. Its decisions (10 and 11 Dec 2026, the user): our own previews, only sizes the picture prints well (greyed under 100 dpi, a warning under 150), gifts sent to any address with a note, MementoAstra's Printful code, 35% left after Printful's cost and Stripe's fee with postage on top, posters, framed posters, canvases, mugs and postcards, any signed-in member with a verified email, everywhere Printful posts, no samples.

Left, when you say:
- **The map's poster** (the statistics panel's "Map Poster") as a poster or framed poster. A phone's browser can't draw 70 × 50 cm at 300 dpi (an iPhone's Safari stops at about 16.7 million pixels, about 175 dpi): the server could draw the print file, or phones get fewer sizes.
- **Printed postcards from the postcard maker:** its card (3:2) as the front, 1800 × 1200 at 300 dpi.
- **A photo on the map ordered from the map:** the photo viewer and a country's "Print or download" opening the shop with that photo (its original on a paid plan).
- **Jigsaws**, not among the first products; **Printful alone, or Gelato too** (for photo books later).

**Tests:** as the store's: client unit, server unit and integration (the in-memory Printful, a fake Stripe, real webhook signatures), and mock-mode end to end.
