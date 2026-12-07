# Jobs

Started 7 Dec 2026, while talking over Goals.md: 1,000 paying members within a year of launch day, with very little spent on ads. These are the jobs still missing for that goal, each with a plan to build it. New jobs are added here as we talk, and a job leaves once it's built and written up in CLAUDE.md and the docs.

Every job gets client unit tests, server unit and integration tests, and end-to-end tests (the user's rule). The mock mode gets its handler, and docs/API.md, docs/SITE-DESIGN.md and CLAUDE.md are kept in step with the code.

## The list

They're ordered by how directly each one turns visitors into paying members.

| # | Job | Size | Waiting on |
| --- | --- | --- | --- |
| 1 | Free trials: "Try Business", "Try First Class" | Medium | With a card or without (`WAITING-ON-YOU.md`) |
| 2 | One upgrade dialog at every limit | Medium | Job 1, for its Try buttons |
| 3 | Where sign-ups come from, and inviting the people who look at a shared map | Medium | Whether the sharer's free month goes on shared maps |
| 4 | Finish Google Analytics | Small | Jobs 1 and 2 add two of its events |
| 5 | Prices in the visitor's own currency | Medium | Your price list per currency |
| 6 | Creator payouts | Medium | Nothing; the creator agreement follows it |
| 7 | Story-shaped pictures (9:16) | Small | Nothing |
| 8 | Videos for TikTok, Reels and Shorts | Big | Nothing |
| 9 | A link-in-bio address | Medium | The name and domain |
| 10 | A colour-in map with no sign-up | Medium | Nothing |

**Done already** (7 Dec 2026): the site never calls itself an app. The FAQ and the map's tips say it's a website you add to your home screen, and the Google Play idea is gone from FEATURE-PLAN.md.

---

## 1. Free trials: "Try Business", "Try First Class"

**Decided (7 Dec 2026, the user):**
- A free member sees "Try Business" and "Try First Class".
- A Business member sees only "Try First Class", as it's the only step up.
- Each trial lasts 30 days.

**Open:** whether a trial takes a card. Until you decide, build it without one (below), as that needs nothing from Stripe.

**Today:** only a promo code gives a free month. It's a 30-day Stripe trial with a card on the first paid Checkout (`services/billing/promo.js` `promoTrialFor`, `Profile.promoTrialUsedAt`).

**How (without a card):**
- **A trial is a complimentary membership.** It's a `PlanGrant` of one month on the chosen plan, with the reason "Free trial", made by `POST /api/billing/trials { plan }` (verified email, rate limited per user).
- **A Business member keeps paying Business.** `effectivePlan` already takes the best of the subscription and any grant, so they get First Class for 30 days, then Business again. Nothing in Stripe changes.
- **Once per plan per account.** A new table `PlanTrial` (`userId`, `plan`, `startedAt`, `endsAt`; unique on user and plan). Someone who tried Business can still try First Class later. There's no trial of a plan the account has paid for, or of one it has better.
- **Who sees which:** `trialChoices(plan, usedTrials, paidPlans)` in `server/src/utils/plans.js`, tested and copied in the client. `GET /api/billing` carries `trials: ['REGULAR', 'PREMIUM']`.
- **Where the buttons go:**
  - the upgrade dialog (job 2);
  - the Pricing page's plan tickets ("Try free for 30 days");
  - the account page's "Your plan" card.
- **While it runs:**
  - a note in the map's notes stack (`MapTagStack`): "First Class trial: 12 days left", with "Keep First Class" (Checkout);
  - emails 7 days and 1 day before the end, from the daily cron (`sendMemoryEmail`'s way, with its daily limit).
- **When it ends,** the "stop paying" rules apply: nothing is deleted, and a country over the cap keeps its photos but takes no more.
- **With a card instead:** Economy members only. It's today's promo trial for anyone, at Checkout (`trial_period_days`). A Business member's First Class trial would still be a grant, because a Stripe trial would also pause their Business payments.
- **A cost to watch:** First Class trials can upload videos, which Cloudflare Stream bills by stored minutes. Watch the bill in the first months.
- **Creator codes:** today their perk is the free month. Once everyone has one, a code needs something more (open, `WAITING-ON-YOU.md`). Until decided, a code's sign-up keeps its card trial.
- **Measuring it:**
  - GA's `start_trial` (job 4);
  - the admin overview's trials running, ended and turned into payments (job 3).

**Tests:**
- **Server unit:** `trialChoices`. Economy sees both plans, Business sees First Class, First Class sees none; a used trial is gone; a plan once paid for gets none.
- **Server integration:**
  - starting a trial works;
  - the same plan twice gets a 409, and an unverified account a 403;
  - a Business subscriber's First Class trial shows in `GET /billing`, and their map's photo cap becomes 1,000;
  - when the grant ends, the plan goes back.
- **Client unit:** the buttons per plan on the Pricing page, the account card and the dialog; the days-left note.
- **Mock:** the trial route in `dev/mock/handlers/billing.js`, the rules copied in `dev/mock/plans.js`.
- **End to end:**
  - an Economy member starts a Business trial from the photo cap and uploads a 31st photo of France;
  - a Business member sees only "Try First Class".

## 2. One upgrade dialog at every limit

**The user's wish:** a dialog that tells people to upgrade when they hit a limit, with tests, placed everywhere it's needed.

**Today:** each limit is a line of text with a link, either `components/plans/PlanUpgradeLink.jsx` ("Upgrade your plan" for the owner, "See the plans" for anyone else) or the uploader's button. Only a new map past the free ones has a dialog (`ExtraMapDialog`).

**How:**
- **The dialog:** `components/plans/UpgradeDialog.jsx` (lazy, portalled, a `Modal`), opened through `useUpgradeDialog().open(limit, numbers)`. It shows:
  - what was hit: "France is full: 30 of 30 photos";
  - what each higher plan gives for it: "Business: 200 photos of each country", "First Class: 1,000";
  - the prices (in the visitor's currency once job 5 is done);
  - the buttons: "Try Business free" and "Try First Class free" (job 1), "Choose Business" (Checkout), and "Compare the plans".
- **The words:** `utils/plans/upgradeReasons.js`, one entry per limit, for each plan.
- **Someone who isn't the owner** (an editor on another person's map) can't upgrade that map, as its plan is the owner's. The dialog says so ("Ask Charlie, the map's owner") and offers nothing to buy.
- **First Class at a limit:** the words alone, with no upgrade offered.
- **The server says which limit.** Each 409 or 402 reply for a plan limit gains `limit` (`photosPerCountry`, `storage`, `videos`, `photoShows`, `postcardFront`, `extraMap`) plus `used` and `max`. So a refused save opens the same dialog, not only the checks made before it. Today these replies carry a message only (`utils/planLimits.js`).

**Every place:**

| Limit | Where | Today | What lifts it |
| --- | --- | --- | --- |
| Photos of a country | `PhotoUploader` (before uploading, from `uploadRules` and `photoCounts`), and the upload's 409 | A line and a link | Business 200, First Class 1,000 |
| Storage | The upload's 409 | A message | First Class 200 GB |
| Videos | `PhotoUploader` when a video is picked on Economy or Business; the upload panel's "Upgrade to First Class" | A button | First Class |
| Originals | `PhotoUploader` and "Print or download" on Economy, as a quiet note: "Economy keeps a print copy; Business keeps your originals" | Nothing | Business |
| Saved slideshows | `ShowMakerDialog` when the map has its plan's number | A note and "See the plans" | Business 25, First Class 100 |
| Postcard fronts | `PostcardPictureFields`' locked Landmarks and Your photo tabs | "See the plans" | Business |
| A new map past the free ones | `MapSwitcher`, the 402 from `POST /maps` | `ExtraMapDialog` | Stays as it is: an extra map is its own purchase |
| A locked map | `MapPlanBanner` | `ExtraMapDialog` | Stays as it is |
| Ad cards on Economy | Under an `OfferTile`: "No ads with Business" | Nothing | Business. Optional: ask the user before adding it |

**Analytics:** GA's `view_promotion` when the dialog opens and `select_promotion` on a button, with `promotion_id` set to the limit's key (never a place or id). That shows which limits sell.

**Tests:**
- **Client unit:**
  - the words for every limit and plan: Economy sees two plans, Business one, First Class none;
  - owner versus editor;
  - each place opens the dialog: the uploader at the cap, a video on Business, the show maker full, a locked postcard tab, a 409 reply;
  - every `limit` the server can send has words. Compare the two lists, as other copied rules are compared.
- **Server integration:** every plan-limit reply carries `limit`, `used` and `max`.
- **End to end** (mock mode, the badge's Plan dropdown):
  - Economy at France's 30 photos opens the dialog;
  - a full show maker, a locked postcard tab, and a video on Business each open it;
  - an editor on someone else's map is told to ask the owner.
- **Done when:** `PlanUpgradeLink` has no uses left (delete it).

## 3. Where sign-ups come from, and inviting the people who look at a shared map

**The problem:**
- The share pages (shared maps, slideshows, postcards, games, joins) pause Google Analytics on purpose, as their addresses are secret.
- GA only counts people who accept cookies.

So sign-ups that come from a shared link show as "direct", and GA's totals are low. The server should count instead.

**How:**
- **Note where the visit started.** The first page of a visit records a source for the visit (sessionStorage `mpv:signupSource`), in this order:
  1. a share page records its kind: `shared-map`, `shared-trip`, `show`, `postcard`, `guess`, `embed`, `challenge`, `vs`, `invite`, `gift` or `referral`;
  2. else `utm_source` (creators' and our own posts' links);
  3. else the referring site's name, from a short list (google, instagram, tiktok, pinterest, reddit, facebook, youtube);
  4. else `direct`.

  Never a code or an id.
- **Keep it on the account.** It's sent with the sign-up as `promoCode` is (`/sign-up/email` body `signupSource`), checked against the list in the before hook, and kept on `Profile.signupSource` (a migration).
- **Show it in the admin overview:**
  - sign-ups, verified accounts, trials and paying members by source, for the last 30 days and all time;
  - the funnel: signed up → verified → a country marked → a photo → shared → trial → paying.

  All of it comes from the database, so every account counts, cookies or not.
- **"Make your own map" on shared maps and trips.** Today a shared map has no call to action besides the toolbar's Home stamp. The slideshow, postcard and game pages and the embed already have one, with campaign tags.
  - Add a small tag to shared maps and shared trips: "Make your own travel map, free". It links to sign-up with `?utm_source=shared&utm_medium=map` (or `trip`).
  - Tag the Vs and challenge join pages' sign-up buttons and the invite page the same way.
- **An invitation once they've looked around** (added 7 Dec 2026, the user's question: "do we at any point when someone is looking at a map shared with them have a sign up modal or make an offer to them?" Today, no). Not a pop-up on arrival: they came to see a friend's map, and on a first visit the cookie pop-up is already there. **Decided (7 Dec 2026, the user):** "agreed not a pop up on arrival but we need a signup / get a free amount of time thing somewhere". So the card always offers free time: today, a first month free needs a code (the sharer's, below); once job 1 is built, "Try Business or First Class free for 30 days" works without one.
  - **When:** after they've opened three countries, or a minute on the map, or when a slideshow ends.
  - **What:** a card rises from the foot, once a visit: "Like Charlie's map? Make your own: it's free and takes a minute." Its buttons are "Make my map" (sign-up, tagged as above) and "Not now" (closed for the visit, in sessionStorage).
  - **Where:** shared maps and shared trips. Never on the embed, and never over an open panel or the photo viewer.
- **The sharer's free month** (to decide, `WAITING-ON-YOU.md`). The card could carry the map owner's own invite code (built: "Give a month, get a month", `PromoCode.ownerId`). Then the person looking gets a free month "from Charlie", and Charlie gets a month free when they pay. It rewards sharing, so people share more.
  - **The server:** the shared map's reply gains `inviteCode` only when the owner has one and their Settings switch allows it ("Offer people who see my map a free month from me").
  - **A clash with job 1:** once everyone gets a trial, the free month alone is nothing special, the same question as creators' codes. The owner's reward still works.
- **The privacy policy** says we note how an account found us (only the kind of page), with a new version.

**Tests:**
- **Client unit:**
  - a share page beats a campaign tag, which beats the referrer, and the first page of the visit wins;
  - nothing secret is kept;
  - the shared map's tag;
  - the invitation card: when it comes (three countries, a minute, a slideshow's end), once a visit, never over a panel or on the embed;
  - the owner's code carried, or none.
- **Server unit:** the list and its cleaning.
- **Server integration:**
  - a sign-up stores its source, and an unknown one is dropped;
  - the overview counts by source;
  - the shared map's `inviteCode` appears only when the owner has a code and allows it.
- **End to end:**
  - open a share link, sign up, and the account has `shared-map`;
  - the tag is on a shared map and not on your own;
  - the card comes after three countries, "Not now" keeps it away for the visit, and "Make my map" carries the owner's code to sign-up.

## 4. Finish Google Analytics

**Today** (`utils/analytics/siteActions.js`): `sign_up`, `mark_country`, `upload_photos`, `share`, `begin_checkout` and `purchase`.

**Events to add:**

| Event | When | What it carries |
| --- | --- | --- |
| `login` | Signing in | `method: email` |
| `map_set_up` | `/welcome` finished | `group_type`: solo, couple or family |
| `start_trial` | Job 1 | `plan` |
| `view_promotion`, `select_promotion` | Job 2 | `promotion_id`: the limit's key |
| `make_keepsake` | A poster downloaded, a postcard sent, a slideshow saved, a guess game made, a video made (job 8) | `content_type` |
| `join_group` | Joining a challenge or a Vs comparison, accepting an invite | `content_type`: challenge, vs, map or trip |
| `unlock_achievement` | A badge earned (the award pop-up) | `achievement_id`: the badge key, with the place taken out of collection keys (`collect-gold`, never `collect-it-gold`) |
| `mark_landmark` | "Been here" ticked, or a photo's landmark confirmed | `method`: tick or photo |
| `redeem_gift` | A gift redeemed | `plan` |
| `add_to_home_screen` | The browser's `appinstalled` | Nothing |
| `select_content` | A 3D model's card opened | `content_type: landmark_model`, so we see whether the models draw people in |

**Fixes:**
- **The checkout's currency.** `begin_checkout` and `purchase` say `GBP` whatever was paid; take it from the checkout once job 5 is done.
- **Campaign tags on every link back to us.** Job 3 covers the share pages. Creators' links are `/?code=CODE&utm_source=creator&utm_medium=<tiktok|instagram|youtube>`, with no code in the tags, as GA never gets codes. Each creator's own numbers come from the promo codes page.
- **The privacy policy** (`termsData.js` 1.5.1 lists the events) gains the new ones, with a new version.

**Settings in GA4** (you do these in GA's admin):
- mark `sign_up`, `start_trial` and `purchase` as key events;
- turn off "Page changes based on browser history events" in Enhanced measurement (the site sends its own redacted page views);
- add `checkout.stripe.com` to "List unwanted referrals", or every return from Checkout starts a session credited to Stripe;
- register custom dimensions for the events' parameters (`method`, `content_type`, `plan`, `interval`, `item`, `status`, `promotion_id`, `group_type`), or they don't show in reports;
- set data retention to 14 months;
- add a filter for your own address (internal traffic);
- link Search Console.

**Read the totals from the admin overview** (job 3). GA only sees people who accepted cookies, so use it for paths and drop-offs.

**Tests:**
- `tests/unit/utils/analytics/siteActions.test.js` gains each new tracker: the parameters, and never an id, name or place.
- Each place that fires one gets a unit test that it does, and only once.
- The privacy text's list is compared with `ANALYTICS_EVENTS`, so a new event can't be left out of it.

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
  - GA's currency (job 4).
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

## 6. Creator payouts

**Decided (7 Dec 2026, the user):**
- $5 for each follower who signs up with the creator's code and pays for Business, and $10 for First Class, on top of the creator's free First Class;
- paid only once we've earned it back, after a month or two.

**The rule (suggested):** a follower counts once they've made two monthly payments or one yearly payment, and the last of those is past its 14-day refund window. Two monthly payments of Business come to about £9.30 after Stripe's fee, well over $5. A trial's $0 invoice never counts.

**How:**
- **Count the payments.** The webhook also takes `invoice.paid` (add it to the webhook's events in Stripe's dashboard). For an invoice with `amount_paid > 0`, on the subscription of an account that signed up with a creator's code (`Profile.promoCodeId`, a code with no `ownerId`, so not a member's invite code), it counts the payment on a new `CreatorBounty` row.
  - One row per follower: `promoCodeId`, `followerId` (unique), `plan`, `payments`, `amountCents`, `currency` USD, `earnedAt`, `payableAt` (14 days after the last counted payment), `paidAt`, `paidNote`, `cancelledAt`.
  - Each invoice counts once: the webhook already records event ids.
- **Refunds:** a `charge.refunded` on a counted payment, before the bounty is paid, cancels it.
- **Never paid:** for the creator's own accounts, or for a follower who looks like the creator (the same card). One bounty per follower, ever.
- **The admin's "Creator payouts" page** (`/admin/creators`):
  - each code's followers, paying members, bounties earned and payable now, and paid;
  - "Mark paid" with a note (the PayPal or Wise reference);
  - a CSV of what's due;
  - monthly, by hand, at first.
- **Later:** a creator's own page with their numbers (FEATURE-PLAN.md, "Creators' cut and their own page").
- **Then the agreement.** `docs/business/CREATOR-AGREEMENT.md` gains the amounts, the rule above, monthly payment in dollars by PayPal or Wise, that their tax is their own, and that bounties stop when the code is turned off. A lawyer reads it, as with the rest of the agreement.

**Tests:**
- **Server unit:** the rule (two monthly payments, or one yearly; a $0 invoice; a refund).
- **Server integration** (the fake Stripe's signed webhooks):
  - two `invoice.paid` events earn a bounty;
  - a refund before it's payable cancels it;
  - a member's invite code earns nothing;
  - the admin marks a bounty paid.
- **Client unit:** the payouts page.
- **End to end:** the mock's admin sees a payable bounty and marks it paid.

## 7. Story-shaped pictures (9:16)

**Today:** the share cards are 1080 × 1350 (4:5, Instagram's feed): the map, a trip, badges, medals, Vs, One Shots and the year. Stories, Reels covers, TikTok's photo posts and WhatsApp status are all 9:16 (1080 × 1920).

**How:**
- **The drawing:** `drawShareCard` takes `format: 'post' | 'story'`. A story keeps words out of the top and bottom 250 px or so, where the apps' buttons and the link sticker go.
- **The choice:** `ShareCardPreview` gets a "Post" and "Story" switch, and the share dialog sends the one chosen.
- **The year in travel** as story slides, one picture per slide.
- **The poster as a phone wallpaper** (FEATURE-PLAN.md).

**Tests:**
- **Client unit:** the sizes; no words in the kept-clear bands, measured by the layout function.
- **End to end:** `shareCard.spec.js` downloads a story and reads its size.

## 8. Videos for TikTok, Reels and Shorts

Moving pictures are what sell on those apps. Three, all made in the browser, so they cost nothing to serve.

### a. The map reveal

- **What:** the world fills in country by country in the order you went. Each country gets its star pressed on, the count climbs and the strings draw, and it ends on the total and the site's address.
- **Why first:** it's the strongest of the three ("POV: twelve years of travel in fifteen seconds"). FEATURE-PLAN.md has it as "A visited-country animation" and the scratch-off reveal.

### b. The slideshow as a video

Photos with a slow pan and zoom, the countries' poster title cards, and an end card (FEATURE-PLAN.md, "A slideshow video for Instagram and TikTok").

### c. The passport flicked through

Page by page, with the stamps landing.

### How

- **Drawing and encoding:**
  - every frame is drawn on a canvas, with the share card's `drawMap` and the poster's drawing already there;
  - encoded as an H.264 MP4 with WebCodecs' `VideoEncoder` and a small MP4 muxer (Mediabunny, say; check its licence and size first);
  - 1080 × 1920 at 30 frames a second, 10 to 30 seconds.
- **Older browsers:** MediaRecorder where WebCodecs is missing. It makes WebM, which some apps refuse, so say so.
- **Loading:** its own lazy chunk, with a name the ad blockers' lists pass (`check-blocker-names`).
- **Sharing:** the phone's share sheet with the file (`navigator.share({ files })`), else a download.
- **No music.** We have no licences; people add a sound in the app, which also helps their reach.
- **Branding:** a small corner mark and the end card, on every plan.
- **Privacy:** never hidden photos, and never from a share link.

**Tests:**
- **Client unit:** the scenes come from the map's visits in first-visit order; hidden photos are left out; the timings.
- **End to end:** make a three-second reveal in mock mode, then read the file's boxes (`videoFile.js` already reads MP4s): a video track of 1080 × 1920.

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

## 10. A colour-in map with no sign-up

FEATURE-PLAN.md has the idea. It's for searches such as "map of where I've been". Hacker News and r/InternetIsBeautiful want something people can use without signing up, so it's for the launch too.

**How:**
- **The page:** a public, pre-rendered page (address to choose) with the world map. Tap the countries you've been to and see the count, the continents and the UN's 193, plus a share picture (post and story).
- **Saving it:** "Save it: make a free account" carries the ticks into the new map (localStorage, then `POST /maps/:mapId/visits/quick-fill` after `/welcome`, as "Where have you been?" does).
- **Nothing is written to the server before sign-up.**
- **Search:** in the sitemap, with its own title and description.
- **Speed:** the world map's code is big, so check Lighthouse on a phone.

**Tests:**
- **Client unit:** the ticks are kept and carried over.
- **End to end:** tick five countries, sign up in mock mode, and the new map has them.
- **The build:** `check-seo` and `check-meta` pass.
