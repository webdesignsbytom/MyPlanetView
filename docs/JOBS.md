# Jobs

The jobs still to build towards the goal set on 7 Dec 2026, while talking over Goals.md: 1,000 paying members within a year of launch day, with very little spent on ads. Each has its plan below. New jobs are added here as we talk; once a job is built and written up in CLAUDE.md and the docs, it leaves this file and its note goes to [HISTORY.md](HISTORY.md), under its number (code and docs cite done jobs as "JOBS.md job N").

The one list of everything still to do, these jobs included, is [todo.md](todo.md); this file keeps each job's plan.

Every job gets client unit tests, server unit and integration tests, and end-to-end tests (the user's rule). The mock mode gets its handler, and docs/API.md, docs/design/site-design.md and CLAUDE.md are kept in step with the code.

## The list

Ordered by how directly each one turns visitors into paying members. Jobs keep their numbers, as the done ones are referred to by theirs.

| # | Job | Size | Waiting on |
| --- | --- | --- | --- |
| 5 | Prices in the visitor's own currency: the country from their address, EU VAT | Small | The API's own domain; the VAT question |
| 9 | A link-in-bio address | Medium | The name and domain |
| 13 | Emails that keep people, and pause instead of cancel | Medium | The consent question in WAITING-ON-YOU.md |
| 18 | Reviews on Trustpilot | Small | The name and domain |
| 20 | The print shop joined to the map (its own pages are built) | Medium | Your word to join them |

---

## 5. Prices in the visitor's own currency: what's left

The plans, extra maps, gifts, offers, emails and the print shop are built (19 Dec 2026; [HISTORY.md](HISTORY.md) "Jobs done", docs/API.md "Prices in your currency" and "The print shop"). Left:

- **The visitor's country from their address**, a better first guess than the time zone: Vercel's `x-vercel-ip-country` once the API is on its own domain (while it goes through Netlify, Vercel sees Netlify's address; there, a Netlify edge function's `context.geo`). The time zone guess stands until then.
- **EU VAT** (`docs/business/VAT.md`) decides whether the euro prices include it.

**Tests:** an end-to-end run with the `currency` fixture set to `USD` (Pricing, the account page, the upgrade dialog and the shop in dollars), and the country guess's own tests when it's built.

## 9. A link-in-bio address

FEATURE-PLAN.md has the idea; it needs the name and domain first.

**How:**
- **The address:** `<domain>/@name` is a map's share link under a chosen name, for Instagram and TikTok bios.
- **The table:** `PublicHandle` (`handle` unique, `mapId`, `userId`).
- **The rules:**
  - 3 to 30 letters, digits, dots and underscores;
  - reserved words refused;
  - one per map;
  - the map's link access must be on, or the address finds nothing;
  - a name given up is free again after 30 days.
- **Looking it up:** `GET /api/handles/:handle` answers as the share link does, rate limited like share codes.
- **The page:** the shared page, with the "Make your own map" tag (job 3) and its own link preview.

**Tests:**
- **Rules:** unit tests.
- **Server integration:** a name taken, a reserved word, and link access off (404).
- **End to end:** set a name and open `/@name`.

## 13. Emails that keep people, and pause instead of cancel

**The plan: [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md)** (7 Dec 2026, the user: "we need a doc with email plan to get people to stay"). It covers:
- the first fortnight of a new account;
- the trial's emails;
- members' monthly note, "your map misses you" and the year's summary before a yearly renewal;
- leaving: a page offering a pause or yearly before the cancel, one question why, and a "come back" email 30 days after. **Pause instead of cancel is agreed** (the user, 7 Dec 2026: "yes offer pause instead of cancel").

Its "What to build" and order are this job's.

**Waiting on:** the consent question ("On this day", `WAITING-ON-YOU.md`), which these emails share.

**Tests:**
- **Client unit:** the switches and the leaving page.
- **Server unit and integration:** each email's "not sent if" rule and its claim, the lists' unsubscribe links, and the pause.
- **End to end:** pause instead of cancel, in mock mode.

## 18. Reviews on Trustpilot

**Decided (9 Dec 2026, the user):** "we need to be set up on trustpilot for reviews".

**How:**
- **The account:** a free Trustpilot business account for the site's domain, claimed with an email address at that domain, so it waits on the name and domain. Then the company's details, logo, a short description and its category, all saying it's a website, never an app.
- **Asking for reviews, the same for everyone:** every paying member is asked at the same point, never only the ones who seem happy. Trustpilot's rules forbid picking who to ask by how they're likely to review. UK law (the Digital Markets, Competition and Consumers Act 2024) bans fake reviews, and rewards for reviews that aren't disclosed, so a review never earns a free month or a discount.
  - **When:** a month after a member's first payment, one email with a "Review us on Trustpilot" button: one of job 13's emails, with its own switch and unsubscribe link, sent once.
  - **And:** a "Review us on Trustpilot" link on the account page for anyone signed in.
  - **How it's sent:** our own email with Trustpilot's plain review link, so no member's address goes to Trustpilot. If we ever let Trustpilot send its own invitations, the privacy policy needs a line first.
- **Showing them:** job 15's "What members say" already takes reviews: each one chosen goes in `client/src/utils/data/membersSayData.js`, linked to the review, with Trustpilot's rating and the month it was read. Plus a plain "Read our reviews on Trustpilot" link on the Pricing page and in the footer once there are some.
  - **No Trustpilot widget:** it's a script from another site, so the CSP would have to allow it. It may need the cookie consent, and ad blockers can hide it.
  - **No review markup for search:** the SEO playbook's M4.
- **Answering:** a reply to every review, good or bad, from Trustpilot's dashboard, with its email alerts on.
- **Analytics:** a click on the review link is counted, nothing else.

**Tests:**
- **Client unit:** the account page's link, and the Pricing page's and footer's link showing only once it's set.
- **Server unit and integration:** the review email's rule: once, a month after the first payment, never when switched off or unsubscribed.
- **End to end:** the account page's link in mock mode.

## 20. The print shop, through Printful

**The plan: [business/PRINT-SHOP.md](business/PRINT-SHOP.md)** (written 29 Nov 2026; talked over 10 Dec 2026, the user: "it costs us nothing to have a store and sell stuff so why not. i like extra money"; added as a job 11 Dec 2026). Extra money more than paying members, so it comes last in the list; it does nudge towards the paid plans, which keep the originals for big prints.

**Built 11 Dec 2026: the store on its own pages** (the user: "dont build anything into the map yet, jsut get the store going on its own pages, we can intergate the two later"; HISTORY.md "Job 20, the print shop's own pages"; docs/API.md "The print shop"). `/shop`, a product's page, the buyer's orders and `/admin/shop`: a photo from the device on a poster, framed poster, canvas, mug or postcard, priced from Printful's quote, paid through Stripe's Checkout, sent to Printful confirmed once paid.

**Decided (10 and 11 Dec 2026, the user):**
- **Our own previews:** Printful's pictures of each product, downloaded once, with the customer's picture drawn on them in the browser; not Printful's mockup generator.
- **Only what the picture prints well:** a size under 100 dpi after the crop is greyed out with the reason; under 150 dpi it says the print may be soft.
- **Gifts sent home:** any delivery address, and a gift note on the packing slip.
- **MementoAstra's Printful code** reused, ported to the Express server: the API client (`confirm` a query parameter), orders, the webhook, refunds, quotes and retrying.
- **Prices:** 35% left after Printful's cost and Stripe's fee; postage charged on top at Printful's rate.
- **Products:** posters and framed posters, canvases, mugs, and postcards with the customer's own picture.
- **Who orders:** any signed-in member with a verified email (every plan); anyone browses.
- **Countries:** everywhere Printful posts, as MementoAstra.
- **No samples** (the user has used Printful a lot); the wallet is set up.

**Left: joining it to the map** (when you say):
- **The map's poster** (the statistics panel's "Map Poster") ordered as a poster or framed poster. A phone's browser can't draw 70 × 50 cm at 300 dpi (an iPhone's Safari stops at about 16.7 million pixels, so about 175 dpi): the server could draw the print file instead, or phones get fewer sizes.
- **Printed postcards from the postcard maker:** its card (3:2) as the front, 1800 × 1200 at 300 dpi.
- **A photo on the map ordered from the map:** the photo viewer and a country's "Print or download" opening the shop with that photo (its original on a paid plan).
- **Jigsaws**, not among the first products.
- **Printful alone, or Gelato too** (for photo books later).

**Tests** for the next part, as the store's: client unit, server unit and integration (the in-memory Printful, a fake Stripe, real webhook signatures), and mock-mode end to end.
