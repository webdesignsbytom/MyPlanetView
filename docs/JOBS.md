# Jobs

Started 7 Dec 2026, while talking over Goals.md: 1,000 paying members within a year of launch day, with very little spent on ads. These are the jobs still missing for that goal, each with a plan to build it. New jobs are added here as we talk, and a job leaves once it's built and written up in CLAUDE.md and the docs.

The one list of everything still to do, these jobs included, is [todo.md](todo.md); this file keeps each job's plan.

Every job gets client unit tests, server unit and integration tests, and end-to-end tests (the user's rule). The mock mode gets its handler, and docs/API.md, docs/SITE-DESIGN.md and CLAUDE.md are kept in step with the code.

## The list

They're ordered by how directly each one turns visitors into paying members.

| # | Job | Size | Waiting on |
| --- | --- | --- | --- |
| 5 | Prices in the visitor's own currency | Medium | Your price list per currency |
| 9 | A link-in-bio address | Medium | The name and domain |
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
- **Job 4, Google Analytics finished** (9 Dec 2026): nine more events, each counted once where it happens and only after cookie consent: `login`, `map_set_up` (`group_type`), `make_keepsake` (a poster downloaded, a postcard sent, a slideshow saved, a guess game made: `content_type`), `join_group` (a challenge, a Vs comparison, a map or trip invite accepted), `unlock_achievement` (the badge key; a country collection's as `collect-gold`, never with its place), `mark_landmark` (`method`: tick or photo), `redeem_gift` (the plan), `add_to_home_screen` and `select_content` (a 3D model's card opened, never which one). Joining, invites and gifts happen on pages whose address holds a code, where analytics is paused: those events wait in the page and are sent on the next ordinary page, only with consent already given, five at most. `begin_checkout` and `purchase` say the currency the server's prices are in (pounds until job 5) and, for a founding member, the founding price (it said the usual price). Each promo code on the admin page has a sign-up link per platform, TikTok, Instagram, YouTube and anywhere else, tagged `utm_source=creator&utm_medium=<platform>`, so analytics sees the platform and never the code (you chose the sign-up page, as today, since only its form says what the code gives). The privacy policy lists every event (1.9.0), and a test fails if an event is added without it. The GA4 settings left for you are in docs/todo.md, section 4.

- **Job 6, creator payouts** (9 Dec 2026; docs/API.md "Creator payouts"): $5 for each follower who signs up with a creator's code and pays for Business, $10 for First Class, earned at two monthly payments or one yearly one and payable 14 days after the payment that earned it, once it's past the refund window. The webhook counts each paid invoice (`invoice.paid`) with money in it on the follower's one bounty, ever: a trial's $0 invoice never counts, nor a change of plan's prorations, nor extra maps alone. A refund of a counted payment before the bounty is paid cancels it for good (`charge.refunded`, matched by the payment). Nothing for a member's invite code, a code for life, a code turned off, or the creator's own account, which an admin links on the code by its email address (your choice). A follower who pays with the same card as another follower of the same code is held for an admin, who pays it or cancels it (your choice: a couple may share a card). The admin page `/admin/creators` (Creator Payouts) states the rule, what's payable now with a CSV of it per creator, and each code's followers with where each stands; "Mark paid" takes a creator's payable bounties together with the PayPal or Wise reference. The creator agreement says the amounts and the rule (`docs/business/CREATOR-AGREEMENT.md`). Left for later: a creator's own page with their numbers (FEATURE-PLAN.md, "Creators' cut and their own page"). Add `invoice.paid` to the webhook's events in Stripe (docs/todo.md, section 4).
- **Job 17, the photo scan from a folder** (10 Dec 2026; docs/API.md "The photo scan"; the page is `/scan`): "Scan a folder of photos" on the account page, the country list ("Scan your photos", for the owner and co-owners) and `/welcome` (a box under the form: "Then scan a folder of my photos…", which opens the scan for the map once it's saved). A folder (or some photos) is read on the person's own computer, six photos at a time, with how far it's got and Stop: only each photo's date and GPS position, nothing uploaded, and the page says so. JPEG and HEIC are read (an iPhone's photos copied to a computer are HEIC). Each position finds its country with the map's own outlines in the browser (the lookups moved out of mock mode into `client/src/utils/map/`, loaded only when a scan starts), and a UK photo its nation too. Then the countries, the earliest first, each with its photos and first and last day, all ticked; "Colour in N countries" marks them visited on the map chosen (one you own or co-own) through the quick fill, which now takes each country's first visit and sets it only where the map has none or a later one (no verified email needed, as before). Then each country's photos can be uploaded, all or chosen, oldest first, under the map's plan: on Economy that's where 30 photos a country meets "Make room for more" and the upgrade dialog, and the dialog opens by itself after an upload that left photos out. Each upload carries a key made from the photo's size, time and position (`scan:photo:…`), so scanning the same folder again never uploads a photo twice. HEIC photos are counted but not uploaded (save them as JPEGs first, as the uploader says). Left for later: suggesting trips from photos close together in time (FEATURE-PLAN.md "Photos sorted by date into trips"), phones (their photo pickers can take the location off), and a whole photo library rather than a folder (FEATURE-PLAN.md "Photo scan").
- **Job 3, where sign-ups come from, and inviting the people who look at a shared map** (10 Dec 2026; docs/API.md "Where sign-ups come from"): the first page of a visit notes how it started, in the browser for the visit: a share page's kind (`shared-map`, `shared-trip`, `show`, `postcard`, `guess`, `embed`, `challenge`, `vs`, `invite`, `gift`, and `referral` for a member's invite link), else the link's `utm_source`, else the referring site (Google, Instagram, TikTok, Pinterest, Reddit, Facebook, YouTube, or "another site"), else `direct`; never a code or an id. The sign-up sends it, and the account keeps it (`Profile.signupSource`); anything not of that shape is dropped, never a reason to refuse the sign-up. The admin overview's new card, "Where sign-ups come from", counts every account by source, the last 30 days or all time, through the funnel: signed up, verified, a country marked (a birthplace doesn't count), a photo, something shared, a free trial, paying; from the database, so cookies don't matter. Accounts made before today show as "Not noted". Someone signed out on a shared map or trip sees a tag, "Make your own travel map, free", and, after opening three countries, a minute on the map or a slideshow's end, a card rising from the foot: "Like Sam’s map? Make your own: it’s free and takes a minute. Sam gives you your first month of Business or First Class free." "Make my map" goes to sign-up with Sam's own invite code and `utm_source=shared&utm_medium=map` (or `trip`); "Not now" closes it for the visit. Once a visit, never over a ticket, panel, the photo viewer, a slideshow or another pop-up, never before the cookie pop-up is answered, and never on the embed. The tag carries the code too. The owner's code is made the first time their link is opened, for a verified, active owner; their switch "Offer people who see my map a free month from me" (Settings, "This map", on by default) turns the free month off for every map they own, leaving the card's first two sentences. The Vs, challenge and invite pages' sign-up links are tagged the same way (`vs`, `challenge`, `invite`). The privacy policy says we note how an account found us (1.10.0). The shared reply's field is `invite: { from, code }` rather than the plan's `inviteCode`, as the card needs the owner's first name even with no code.
- **Job 7, story-shaped pictures** (10 Dec 2026): every share picture comes as a post (1080 × 1350, as before) or a story (1080 × 1920), chosen under the picture with "Post" and "Story"; the choice is kept for the visit, so the next picture opens in the same shape. A story's words stay out of its top and bottom 250 px, where the apps put their buttons, the reply bar and a link sticker; the paper and frame run on through them, and a close-up's map can be taller than on a post. A story's file ends `-story.png`, and analytics counts it as a story. The year in travel's last slide has "Make my stories": a tall picture for each slide (the cover with the year big, the places, the photos' counts with the countries that have most, the landmarks stamped, the trips and moments, and the year's card), shared together where the phone takes several files, else saved one after another. Like the card, they show places and counts, never a photo. The poster's "Size" list (it was "Paper size") ends with "Phone wallpaper" (1,290 × 2,796 pixels, the biggest iPhone's screen; no frame, and the map, name, numbers and places sit between the lock screen's clock and its buttons) and "Computer wallpaper" (3,840 × 2,160, the framed poster). Wallpapers have no print partners' offers and no print resolution in the file.
- **Job 8, videos for TikTok, Reels and Shorts** (10 Dec 2026): the statistics panel's "Make a video" (on your own maps, never a share link) makes one of three, upright 1080 × 1920 at 30 frames a second, 10 to 30 seconds, no music: **the map reveal** (the map filling in country by country in the order you first went, each with its gold star pressed on, the count climbing, the place and year under it, your strings drawing from each place to the next, ending on the total, the continents and the site's address; a close-up when the places are near each other), **the photo slideshow** (up to ten photos from all your years in the order taken, each with a slow pan and zoom and its country and month, each country's travel poster before its photos, an opening card with the map and an end card) and **the passport** (its cover in your colour and lettering swinging open, then a page a country in the order visited, the entry stamp landing, then up to four landmark stamps in their own shapes and inks, "and N more stamps", each page turning, and the totals at the end). Made on the device, nothing sent: H.264 MP4 through WebCodecs with Mediabunny (MPL-2.0, unchanged, 57 KB gzipped, its own chunk loaded only to encode; `client/THIRD-PARTY-NOTICES.md`); where WebCodecs is missing it's recorded in real time with MediaRecorder, a WebM where the browser makes no MP4, and the dialog says some apps refuse those. Then the phone's share sheet where it takes the file, else "Save the video". Every video carries the site's address (a corner mark, or under the book) and ends on its card, on every plan. Never a hidden photo, and the passport is read as a viewer sees it (`?as=viewer`), so a stamp from a hidden photo isn't in it; nothing is drawn from a share link. Analytics counts a video made (`make_keepsake`, `video`) and shared (`share`, `method: video`); the privacy policy's line names videos (1.10.0). Left for later: the turning 3D models in a video, and music.

- **Job 19, the capital cities checklist** (10 Dec 2026; docs/API.md "Capital cities"): your idea, free on every plan. 236 capitals from Wikidata (`node images/src/tools/capitals.mjs --cache <folder>`, each one's position checked to fall in its place; `server/src/data/capitals.json` and the client's copy, compared by a test): every place's own, a country's several each on its own line (South Africa's Pretoria, Bloemfontein and Cape Town; Bolivia's Sucre and La Paz), territories' too, and Edinburgh, Cardiff and Belfast, under their nation on a map that splits the UK. A country's ticket says "Capital: Paris" above the landmarks, with an editor's "Been here" tick, or a mark for anyone else. Ticking one marks its place visited (dated today when it's new, its string tied to the place before it, the country celebrated), as a landmark's tick does; unticking takes nothing off the map. The statistics' collector's counts add "Capital cities: 12 of 193" (the UN members' main capitals) with "and N more" for the rest, the ones to go folded away, and "Open the capitals checklist"; the country list has a "Capital cities" button too (no toolbar stamp). The checklist: every capital by continent with its place (a press opens the ticket), a search (accents ignored), the count per continent, and at the top for editors "From your photos": the capitals the map's photos were taken within 20 km of and not ticked, each with "Tick it", never ticked by itself. Badges `capitals-5`, `-25`, `-50`, `-100`, with their stories ("Your fifth capital city", in the order ticked). Share links see the ticks and counts, never the suggestions. "Your data" lists them (`capitalsBeenTo`); a tick counts in analytics as `mark_capital` (`method` tick or photos, never which one), and the privacy policy says so (1.11.0). Not in the passport and no pins on the map, as planned. Israel's, Palestine's and Western Sahara's capitals are held back until the guides' wording is settled (todo.md section 3), so the count can reach 192 of 193 until then. Run `npx prisma migrate deploy` for `20261210140000_capital_visits`.

Jobs keep their numbers, as the others refer to them.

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
