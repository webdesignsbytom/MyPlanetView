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
| 13 | Emails that keep people, and pause instead of cancel | Medium | The consent question in WAITING-ON-YOU.md |
| 21 | The numbers that show whether the prices are right | Medium | Nothing |
| 18 | Reviews on Trustpilot | Small | The name and domain |
| 20 | The print shop joined to the map (its own pages are built) | Medium | Your word to join them |

---

## 5. Prices in the visitor's own currency

**Decided (7 Dec 2026, the user):**
- our own round prices in each currency, not a conversion;
- Stripe picks the currency from where the customer is;
- the Pricing page shows the same prices, with a picker to change the currency.

**Today:** pounds only, everywhere: `CURRENCY = 'GBP'` in both `plans.js` files, and the Stripe prices from the `STRIPE_PRICE_*` keys.

**How:**
- **The price list.** `PRICES` in `plans.js` (both copies) gives each currency's amounts for every plan and extra map, monthly and yearly. **Approved by the user on 19 Dec 2026**, and needed before launch ("it would look bad for people in the US to be charged pounds"):

  | | Business month | Business year | First Class month | First Class year |
  | --- | --- | --- | --- | --- |
  | GBP | £5.99 | £47.99 | £7.99 | £63.99 |
  | USD | $7.99 | $59.99 | $9.99 | $79.99 |
  | EUR | €6.99 | €54.99 | €8.99 | €74.99 |
  | CAD | C$9.99 | C$79.99 | C$13.99 | C$109.99 |
  | AUD | A$11.99 | A$89.99 | A$15.99 | A$119.99 |

  The founding members' prices are a quarter off each, to the penny below, as the pounds are (`foundingPlaces.test.js` checks it):

  | | Business month | Business year | First Class month | First Class year |
  | --- | --- | --- | --- | --- |
  | GBP | £4.49 | £35.99 | £5.99 | £47.99 |
  | USD | $5.99 | $44.99 | $7.49 | $59.99 |
  | EUR | €5.24 | €41.24 | €6.74 | €56.24 |
  | CAD | C$7.49 | C$59.99 | C$10.49 | C$82.49 |
  | AUD | A$8.99 | A$67.49 | A$11.99 | A$89.99 |

  Still to set: the extra maps' prices in each currency (£3.99 / £39 and £5.99 / £59 in pounds).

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
  - GA's currency: `begin_checkout` and `purchase` already say `GET /billing`'s `prices.currency` (job 4), so they follow once the server sends the visitor's;
  - the print shop (`SHOP_BASE_CURRENCY`, its prices, quotes and Checkout, `utils/shop.js` `displayPricePence`): its prices in the visitor's currency too.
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

## 21. The numbers that show whether the prices are right

**Decided (15 Dec 2026, the user):** "we need to make sure we track that data so we can assess", while reworking the regular prices: whether trials turn into payments, how many choose yearly, and which plan they pick.

**Today:** the admin overview counts paying members by plan, those in a free trial and those behind with a payment; "Where sign-ups come from" counts the accounts that started a trial and that pay, by source; GA4 has `start_trial`, `begin_checkout`, `purchase`, `view_promotion` and `select_promotion`; Stripe's dashboard shows cancellations and trials. Not on the site: monthly against yearly, how trials end, and cancellations month by month.

**How:**
- **Monthly or yearly:** paying members by plan and by monthly or yearly (`Subscription.interval`, already stored), and the new paying members each month the same way.
- **How trials end:** per plan, the trials started, still running, turned into a payment and cancelled, over the last 30 days and all time. `PlanTrial` gains when and how it ended, written by the webhook (`recordTrialFromStripe`) when the subscription leaves `trialing`.
- **Cancellations:** the members whose subscription ended each month, by plan and by monthly or yearly, against those paying at the month's start (the business review's aim: under 5% a month). The `Subscription` row is overwritten, so each start and end needs a record of its own.
- **On the admin overview:** a card with these numbers, beside "Where sign-ups come from".
- **GA4:** check `begin_checkout`, `purchase` and `start_trial` say monthly or yearly, and add it where they don't.

**Tests:**
- **Client unit:** the overview's new card and its words.
- **Server unit and integration:** the counts, a trial's ending recorded from the webhook (paid and cancelled), and a subscription's start and end.
- **End to end:** the admin overview's card in mock mode.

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
