# Jobs

The jobs still to build towards the goal set on 7 Dec 2026, while talking over Goals.md: 1,000 paying members within a year of launch day, with very little spent on ads. Each has its plan below. New jobs are added here as we talk; once a job is built and written up in CLAUDE.md and the docs, it leaves this file and its note goes to [HISTORY.md](HISTORY.md), under its number (code and docs cite done jobs as "JOBS.md job N").

The one list of everything still to do, these jobs included, is [todo.md](todo.md); this file keeps each job's plan.

Every job gets client unit tests, server unit and integration tests, and end-to-end tests (the user's rule). The mock mode gets its handler, and docs/API.md, docs/design/site-design.md and CLAUDE.md are kept in step with the code.

## The list

Ordered by how directly each one turns visitors into paying members. Jobs keep their numbers, as the done ones are referred to by theirs.

| # | Job | Size | Waiting on |
| --- | --- | --- | --- |
| 5 | Prices in the visitor's own currency | Medium | Your price list per currency |
| 9 | A link-in-bio address | Medium | The name and domain |
| 11 | Tags on photos and videos, and searching by them | Medium | Talking it over as we build |
| 13 | Emails that keep people, and pause instead of cancel | Medium | The consent question in WAITING-ON-YOU.md |
| 18 | Reviews on Trustpilot | Small | The name and domain |
| 20 | The print shop, through Printful | Big | The prices and the countries to deliver to |

---

## 5. Prices in the visitor's own currency

**Decided (7 Dec 2026, the user):**
- our own round prices in each currency, not a conversion;
- Stripe picks the currency from where the customer is;
- the Pricing page shows the same prices, with a picker to change the currency.

**Today:** pounds only, everywhere: `CURRENCY = 'GBP'` in both `plans.js` files, and the Stripe prices from the `STRIPE_PRICE_*` keys.

**How:**
- **The price list.** `PRICES` in `plans.js` (both copies) gives each currency's amounts for every plan and extra map, monthly and yearly. Pounds are as now. Suggested, for you to set:

  | | Business month | Business year | First Class month | First Class year |
  | --- | --- | --- | --- | --- |
  | GBP | £4.99 | £49 | £9.99 | £99 |
  | USD | $5.99 | $59 | $11.99 | $119 |
  | EUR | €5.99 | €59 | €11.99 | €119 |
  | CAD | C$7.99 | C$79 | C$15.99 | C$159 |
  | AUD | A$8.99 | A$89 | A$17.99 | A$179 |

  EU VAT is still open (`docs/business/VAT.md`), and it decides whether the euro prices include it.
- **Stripe:** each existing Price gains `currency_options` for every currency, so the `STRIPE_PRICE_*` keys stay as they are. Checkout shows the customer's local currency when the Price has it, and the Session's `currency` sets the one chosen with the picker. Not Adaptive Pricing, which converts automatically, adds 2 to 4% for the customer, and doesn't go with our own prices per currency.
- **Which currency to show:**
  - from the visitor's country: Vercel's `x-vercel-ip-country` once the API is on its own domain (while it goes through Netlify, Vercel sees Netlify's address; there, a Netlify edge function's `context.geo`);
  - else the browser's time zone;
  - the picker overrides either, remembered in localStorage and on the profile.
- **One currency per customer.** Stripe won't change a customer's currency while they have a subscription, so the account's currency is fixed at its first Checkout. After that, the picker says "Your plan is billed in US dollars".
- **What else is in pounds today:**
  - gifts (`price_data` with `gbp`);
  - the friend reward's credit (`services/billing/referrals.js`: the customer's balance must be in the customer's currency);
  - the invite offer's coupon (`inviteOffer.js`: `amount_off` needs `currency_options`);
  - extra maps, and `pricesView()` and `GET /billing` (prices per currency);
  - `formatPence`, which becomes `formatPrice(amount, currency)` with `Intl.NumberFormat`;
  - the Pricing page, the FAQ's price answer, the plan dialogs and the terms' prices;
  - GA's currency: `begin_checkout` and `purchase` already say `GET /billing`'s `prices.currency` (job 4), so they follow once the server sends the visitor's.
- **Pre-rendering:** the Pricing page is pre-rendered, so its first render can't depend on where the visitor is. The build draws one currency (to decide: US dollars, as most visitors will be outside the UK), and the page switches after hydration, as the footer's year does.

**Tests:**
- **Server unit:** every plan and extra map has every currency; the coupon's and reward's amounts per currency.
- **Server integration** (the fake Stripe):
  - Checkout gets the chosen `currency`;
  - a gift in dollars;
  - the friend reward in the customer's currency;
  - a customer billed in dollars can't switch.
- **Client unit:** `formatPrice`; the picker; the Pricing page after hydration.
- **End to end:** with the mock's currency set to USD, Pricing, the account page and the upgrade dialog show dollars.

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

## 11. Tags on photos and videos, and searching by them

FEATURE-PLAN.md has the idea. It keeps members more than it brings new ones. We talk it over as we build it (the user, 7 Dec 2026), so this is a starting point, not a fixed plan.

**Decided so far** (7 Dec 2026, the user):
- **No room in a gallery:** tags are in a menu of their own that opens, where they're seen and changed.
- **Everyone can search:** anyone who can see a photo can search by its tags, visitors on a share link too.
- **Only the map's people change them:** the owner, co-owners and editors add or take off tags.

**Where (to look at together):**
- **The photo album:** a "Tags" button beside "Play my world", "Add photos", "Make a slideshow" and "Saved slideshows". It opens the map's tags, each with how many photos have it, and a search box that also finds what the map already knows: a country, a landmark, a trip, a year, a moment's kind (safari, dive, beach), a One Shot, a caption's words. Choosing one shows only those photos, with "Play these". For editors: "Tag photos", to pick several photos and add a tag to them all at once, and renaming or deleting a tag across the map.
- **The photo viewer** (a photo opened from a country's ticket, a trip's Photos card or the unplaced photos): a "Tags" button under the photo, with the caption, landmarks and themes, opening that photo's tags. Editors add and take off tags there.
- **Not in the album's full-screen viewer:** it stays the picture and its title (the user's wish, 16 Nov 2026).
- **Share links:** the album and the viewer as above, search only.
- **The pickers that choose photos:** making a slideshow, a monthly theme's "Choose photos" (photos tagged with the theme's word first), and a postcard's "Your photo".
- **To decide when we design it:** should a country's ticket and a trip page's Photos card get a "Tags" button too, to search just that country's or trip's photos by tag? A country's ticket already has "Play slideshow", "Add photos" and "Plan a trip" above its photos, and a trip's Photos card has buttons of its own, so one more could crowd them, on phones most. Claude's suggestion: leave them out at first. The album's search covers the whole map and can be narrowed ("France" and "sunset"), and pressing a photo in either place opens the photo viewer, whose "Tags" button shows and changes its tags. Add them later if they're missed.

**How (first thoughts):**
- **The table:** `PhotoTag` (photo × tag, with the photo's `mapId`), indexed `[mapId, tag]`. A tag is cleaned, matched in lower case and at most 40 characters, with 20 a photo.
- **The routes:**
  - `GET /maps/:mapId/tags`: the tags, with counts.
  - `?tag=` and `?q=` on the photo lists: the map's, a trip's and a share link's.
  - Changing a photo's tags, and tagging many photos at once: editors, verified.
- **Who sees what:**
  - Viewers never see a hidden photo or its tags.
  - Videos are tagged as photos are.
- **What carries them:** "Your data" and travel copies carry them, and the mock mirrors it all.
- **Plans:** free on every plan (Claude's suggestion, to confirm).

**Tests:**
- **Client unit:** the tags menu and the search's words.
- **Server unit and integration:** cleaning, the caps, who may change them, and hidden photos never found.
- **End to end:** tag a photo in the viewer and find it in the album; a visitor on a share link searches but can't change anything.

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

**The plan: [business/PRINT-SHOP.md](business/PRINT-SHOP.md)** (written 29 Nov 2026; talked over 10 Dec 2026, the user: "it costs us nothing to have a store and sell stuff so why not. i like extra money"; added as a job 11 Dec 2026). Its "How it works in the code", "Phases" and "Tests" are this job's. Extra money more than paying members, so it comes last in the list; it does nudge towards the paid plans, which keep the originals for big prints.

**What it is:** people order real things with their own pictures on them, and Printful prints and posts them, to any address. Printful's products are blank: with each order we send the picture.
- **The map's poster** (the statistics panel's "A poster of my map", already built) as a poster or a framed poster.
- **Printed postcards** from the postcard maker: Printful's Standard Postcard, 4 × 6 in, no minimum. The maker draws 3:2 already; the print file is 1800 × 1200, its back's lower left corner left clear for Printful's QR code.
- **Photos** on mugs, canvases and jigsaws.

**Decided (10 Dec 2026, the user):**
- **Our own previews:** Printful's pictures of each product, downloaded once, with the customer's picture drawn on them in the browser; not Printful's mockup generator.
- **Only what the picture prints well:** a photo is offered only the products and sizes it's big enough for, after its crop; the rest greyed, with the reason.
- **Low dpi is said:** a picture that would print soft gets a warning before paying.
- **Gifts sent home:** people abroad sending a little travel gift to their parents: a delivery address that isn't theirs, and a gift note.
- **Reuse MementoAstra's Printful code** (`WorkTop/Memento/MementoAstra`, Next.js): the API client, creating orders (`confirm` is a query parameter, not a body field), Printful's webhook, refunds, shipping quotes and retrying stuck orders, ported to the Express server. Its shop sells fixed designs, so its product publishing isn't needed.

**To settle as we build:**
- **The big poster's file:** a phone's browser can't draw 70 × 50 cm at 300 dpi (an iPhone's Safari stops at about 16.7 million pixels, so it would print at about 175 dpi). The server could draw the print file instead, or phones get fewer sizes.
- **Printful alone, or Gelato too** (for photo books later).
- **The rest of PRINT-SHOP.md's "To decide":** the first products, whether UK postage is in the price, and whether Economy members order (suggested yes).

**Waiting on** (PRINT-SHOP.md "What you do first"):
- a card or wallet balance in Printful, before the first real order;
- samples of the first products;
- the prices and the countries to deliver to. EU orders wait on the accountant's answer to [VAT.md](business/VAT.md) question 8; until then, the UK (Claude's suggestion).

**Tests:** as PRINT-SHOP.md's "Tests": client unit, server unit and integration (a fake Printful and Stripe, real webhook signatures, paid means ordered exactly once), and mock-mode end to end.
