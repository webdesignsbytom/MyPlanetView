# Jobs

Started 7 Dec 2026, while talking over Goals.md: 1,000 paying members within a year of launch day, with very little spent on ads. These are the jobs still missing for that goal, each with a plan to build it. New jobs are added here as we talk, and a job leaves once it's built and written up in CLAUDE.md and the docs.

The one list of everything still to do, these jobs included, is [todo.md](todo.md); this file keeps each job's plan.

Every job gets client unit tests, server unit and integration tests, and end-to-end tests (the user's rule). The mock mode gets its handler, and docs/API.md, docs/SITE-DESIGN.md and CLAUDE.md are kept in step with the code.

## The list

They're ordered by how directly each one turns visitors into paying members.

| # | Job | Size | Waiting on |
| --- | --- | --- | --- |
| 17 | **The photo scan from a folder** (a priority, the user's wish) | Big | Nothing |
| 3 | Where sign-ups come from, and inviting the people who look at a shared map | Medium | Nothing |
| 4 | Finish Google Analytics | Small | Nothing |
| 5 | Prices in the visitor's own currency | Medium | Your price list per currency |
| 6 | Creator payouts | Medium | Nothing; the creator agreement follows it |
| 7 | Story-shaped pictures (9:16) | Small | Nothing |
| 8 | Videos for TikTok, Reels and Shorts | Big | Nothing |
| 9 | A link-in-bio address | Medium | The name and domain |
| 10 | A colour-in map with no sign-up | Medium | Nothing |
| 11 | Tags on photos and videos, and searching by them | Medium | Talking it over as we build |
| 13 | Emails that keep people, and pause instead of cancel | Medium | The consent question in WAITING-ON-YOU.md |
| 18 | Reviews on Trustpilot | Small | The name and domain |

**Done already** (7 Dec 2026):
- The site never calls itself an app. The FAQ and the map's tips say it's a website you add to your home screen, and the Google Play idea is gone from FEATURE-PLAN.md.
- **Job 1, free trials:** "Try Business free" and "Try First Class free", 30 days, each plan once (docs/API.md "Free trials"). Built with no card that morning; job 12 changed that.
- **Job 12, free trials take a card** (the user: "the whole point is they sign up and forget to cancel"): a trial is Stripe's Checkout with a 30-day trial, charged the plan's price when it ends unless cancelled, with the reminders 7 days and 1 day before naming the first payment. A Business member's "Try First Class" moves their subscription to First Class at once, free for the 30 days, the unused Business days taken off the first payment; to stay on Business they change plan before it ends. No new trial while one runs, so free days never follow free days. The terms say so (1.7.0). Left out: one trial per card (Stripe's card fingerprint), so a second account with the same card gets its own trial; it can be added if people abuse it.
- **Job 2, one upgrade dialog at every limit** (docs/API.md "Map limits"). Its last row, "No ads with Business" under an ad card, was added on 9 Dec 2026 at your yes.
- **Job 14, the founding members' price** (9 Dec 2026; docs/API.md "Founding members' price"): Business £3.99 a month or £39 a year and First Class £7.99 or £79 for the first 500 paying members, kept for as long as their subscription carries on. The server counts the places under a lock, so two Checkouts at once never both take the 500th; a Checkout never finished gives its place back after about an hour, and a cancelled trial when it ends. A member keeps the price on a change of plan; once the subscription ends the price is gone, and coming back is at the usual price. The Pricing page, the account page and the upgrade dialog show it with "N of 500 places left", and the account page says "Founding member". No end date in the terms (the 500 are the limit). It's off until the four `STRIPE_PRICE_*_FOUNDING_*` prices are set. Built so PayPal can join later: the place rules take a payment provider's news as plain facts. Job 13's emails can read the account's `founding.standing` to name it.
- **Job 15, what members say** (9 Dec 2026; docs/API.md "Community counts"): the Pricing page says how many countries are coloured in on everyone's maps ("48,210 countries coloured in on My Planet View", counted by the server once an hour, `GET /api/community`, shown only from 1,000), and so does the home page under its button. The quotes and reviews are ready and wait on real ones: each goes in `client/src/utils/data/membersSayData.js` with the person's written yes (`agreed`), and a test refuses one without it. Until there's one, nothing shows; then the Pricing page's "What members say" card under the plans, and the quote marked `home` under the home page's button. Reviews link to the review itself, and the review site's rating says the month it was read. No review markup for search (the SEO playbook's M4: reviews of your own business, marked up by yourself, risk a penalty).
- **Job 16, the daily landmark** (9 Dec 2026; `/daily`, in the footer and the sitemap): one landmark model a day, the same for everyone by the UTC date, from 654 of the 674 on the maps in a fixed shuffled order (`client/src/utils/daily/dailyOrder.js`; a new model goes on its end). The 20 whose name gives their country away (Great Wall, Panama Canal, Monaco's palace…) are left out, as the name shows as a hint after the third miss. Six tries; each miss says how far the landmark is from the middle of the country guessed and which way, with a square (green right, yellow under 1,000 km, orange under 3,000, red further) and an arrow. The result pastes into chats as "Daily landmark #12: 3/6", the squares and the link, never the answer. Played, won, the streak and the best streak are kept in the browser, nothing on the server. Once it's over: the landmark's card (Wikipedia's words, its facts, its photo), "Been there? Tick it on my map" (or "Start your map, free" signed out) and the countdown to tomorrow's. Analytics counts a play and a finish (GA4's `level_start` and `level_end`), never the landmark or a guess; the privacy policy says so. The model is the still picture the country maps draw, not turning: a turning one would need each model rendered from several sides in Blender. Landmark #1 is 9 Dec 2026 (`DAILY_FIRST_DAY`), which can move to launch day.

Jobs keep their numbers, as the others refer to them.

---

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
- **An invitation once they've looked around** (added 7 Dec 2026, the user's question: "do we at any point when someone is looking at a map shared with them have a sign up modal or make an offer to them?" Today, no). Not a pop-up on arrival: they came to see a friend's map, and on a first visit the cookie pop-up is already there. **Decided (7 Dec 2026, the user):** "agreed not a pop up on arrival but we need a signup / get a free amount of time thing somewhere". So the card always offers free time, through the map owner's own invite code (below).
  - **When:** after they've opened three countries, or a minute on the map, or when a slideshow ends.
  - **What:** a card rises from the foot, once a visit: "Like Charlie's map? Make your own: it's free and takes a minute. Charlie gives you your first month of Business or First Class free." Its buttons are "Make my map" (sign-up, tagged as above, carrying Charlie's code) and "Not now" (closed for the visit, in sessionStorage). With no code (the owner turned it off, or isn't verified), the card has its first two sentences only.
  - **Where:** shared maps and shared trips. Never on the embed, and never over an open panel or the photo viewer.
- **The sharer's free month.** **Decided (7 Dec 2026, the user):** "yes use the owner's code on shared maps, on by default". The card carries the map owner's own invite code (built: "Give a month, get a month", `PromoCode.ownerId`). The person looking gets their first month free "from Charlie" when they choose a paid plan, and Charlie gets a month free once they pay (`docs/business/PRICES-AND-OFFERS.md` table 5). It rewards sharing, so people share more.
  - **The server:** the shared map's reply (`GET /shared/:code`, and a shared trip's) gains `inviteCode` unless the owner has turned it off. An owner who never opened "Invite a friend" has no code yet, so the reply makes one with `ensureReferralCode` (`services/billing/referrals.js`), as `POST /users/referral` does, for a verified, active owner only; otherwise `inviteCode` is null.
  - **The owner's switch:** the map setting `offerFreeMonth` (on by default; the server's `MAP_SETTING_FLAGS`, the mock's list), in Settings: "Offer people who see my map a free month from me". It's the owner's own setting, so it covers every map they own.
  - **A clash with the free trials** (job 1, built): now everyone gets a trial, the free month alone is nothing special. Creators' codes give two months since 9 Dec 2026 (the user's decision); members' invite codes, this one's, stay a month, so the card's offer is only the trial again unless they get more too. The owner's reward still works.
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
  - the shared map's `inviteCode` is there by default, made for an owner who had none; null when the owner turns it off, or isn't verified or active.
- **End to end:**
  - open a share link, sign up, and the account has `shared-map`;
  - the tag is on a shared map and not on your own;
  - the card comes after three countries, "Not now" keeps it away for the visit, and "Make my map" carries the owner's code to sign-up.

## 4. Finish Google Analytics

**Today** (`utils/analytics/siteActions.js`): `sign_up`, `mark_country`, `upload_photos`, `share`, `begin_checkout` and `purchase`, and since jobs 1 and 2 (7 Dec 2026) `start_trial` (`plan`, `method`: dialog, account or pricing), `view_promotion` and `select_promotion` (`promotion_id`: the limit's key; `creative_slot`: try, choose or compare).

**Events to add:**

| Event | When | What it carries |
| --- | --- | --- |
| `login` | Signing in | `method: email` |
| `map_set_up` | `/welcome` finished | `group_type`: solo, couple or family |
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

## 11. Tags on photos and videos, and searching by them

FEATURE-PLAN.md has the idea. It keeps members more than it brings new ones, so it's last. We talk it over as we build it (the user, 7 Dec 2026), so this is a starting point, not a fixed plan.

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

## 17. The photo scan from a folder

**Decided (7 Dec 2026, the user):** "we need to make it a priority to finish the photo scan thing". Nothing of it is built yet. The pieces it reuses are: the Polarsteps import reads a folder in the browser, and the uploader reads where and when a photo was taken.

**How:**
- **Step 1, the scan:** "Scan a folder of photos" on `/welcome`, the account page and the country list. The browser reads only each photo's GPS and date (`exifr`, the uploader's `readPhotoMeta.js`), uploads nothing, and finds each country (the mock's point-in-polygon lookup on the map's own shapes, `countryLookup.js`, so it runs in the browser). Thousands of photos, read a few at a time, with progress and Stop.
- **Step 2, the countries:** a list of the countries found, each with its photo count and its first and last day, all ticked; "Colour in N countries" marks them visited with their first visits (the quick-fill route, which needs no verified email, and the first visit only when earlier).
- **Step 3, the photos:** offers to upload each country's photos (all, or chosen), through the uploader, under the plan's caps. That's where a free account meets the 30-photo limit, and the upgrade dialog.
- **Trips:** photos close together in time, away from home, suggested as trips ("Photos sorted by date into trips" in FEATURE-PLAN.md), after the first version.
- **Phones:** after, once we've checked what each phone's photo picker keeps of the location. An iPhone's picker can strip it.
- **Nothing leaves the browser** until the person chooses to upload. The page says so.

**Tests:**
- **Client unit:** reading the folder, the country found for each photo, the first visits, and Stop.
- **Server unit and integration:** the quick-fill with first visits.
- **End to end:** pick a folder of test photos with GPS in mock mode, colour in the countries, and upload one country's photos.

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
