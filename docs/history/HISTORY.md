# History: what's been built

A short record of what the site has and when it came, so the user and Claude can get the picture cheaply. **Keep it short: a line or two a feature, and today's rules only.** The details go in [API.md](../API.md) (how it works), [design/site-design.md](../design/site-design.md) (the look and why) and [reference/CODEBASE-NOTES.md](../reference/CODEBASE-NOTES.md) (files and tests). What's left is in [todo.md](../todo.md) and [FEATURE-PLAN.md](../design/FEATURE-PLAN.md).

Trimmed on 22 Dec 2026 (the user's wish): the first plans from Nov 2026 and the long build notes went, as most had changed since. Git has the old version. Done jobs keep their numbers ("JOBS.md job N").

## The site in brief

My Planet View: a private travel photo album on your own world map. Work began on 14 Nov 2026.

- **The map:** countries marked visited, lived in or want to go; trips (planned, under way, completed, group trips shared between accounts); photos and videos placed by country and landmark; strings between places; moments; country notes; each map's own design (a picture on the sea, country colours), free on every plan; a Christmas style in December and January.
- **Sharing**, Google Docs style: viewers, editors and co-owners; a share link that needs no app and no account. Viewers never get hidden photos, GPS positions or originals.
- **Collecting:** the passport, badges and goals, country collections, the capitals checklist, Life's One Shots, the bucket list, the UN's 193, the flight log, the Wonders page.
- **Keepsakes:** share cards (post or story), the year in travel, posters and wallpapers, postcards, slideshows by link, videos for TikTok, the guess game, Vs mode, friends challenges, the embed.
- **Public pages:** home (the turning globe), about, FAQ, pricing, the daily landmark game, country guides and month pages, the shop.
- **Money:** three plans, extra maps, free trials, the founding price, gifts, the invite offer, creator codes and payouts, special offers, the print shop, travel offer cards and the Travel Desk.

## Plans and money

### Tiers

Economy (free), Business and First Class; `FREE`, `REGULAR` and `PREMIUM` in `server/src/utils/constants/plans.js`. Sell the map, the passport, private sharing and the look, never gigabytes.

| | Economy | Business | First Class |
| --- | --- | --- | --- |
| Price | Free | £5.99 a month, £47.99 a year | £7.99 a month, £63.99 a year |
| Photos per country, on each map | 30 | 200 | 1,000 |
| Best copy kept | A 2,400 px print copy (JPEG, no location) | The original | The original |
| Videos | No | No | 20 per country, 3 minutes each |
| Offer cards, for others viewing your maps | Every 12 photos | Every 24, for non-paying viewers | None |
| Storage safety net, each map | None | 50 GB | 200 GB |
| Saved slideshows | 2 | 25 | 100 |
| Passport cover | Burgundy and gold | Navy and silver | Black and gold |

- Prices in pounds, US dollars, euros, Canadian and Australian dollars, each its own round amounts, never a conversion (job 5). US dollars until the page knows where you are; an account keeps the currency it first pays in. Price lists lead with the yearly price as a monthly figure.
- Every plan gets sharing with unlimited viewers, the passport, challenges, slideshows, country guides, the Travel Desk, tags and "Download my data" (GDPR: a copy of your data can't be a paid perk).
- Downgrades never delete anything: countries over the new cap just take no new photos.
- Paid members' maps show a supporter badge on their banner (off in Settings).
- Storage costs pennies (R2 is $0.015 a GB a month), so prices are about value, not cost.

### Maps

- Every account owns 3 maps free: the main one on the account's plan, the other two on Economy's limits. Each extra map paid for (£2.99 a month or £29 a year; £3.99 or £39 on First Class: the user's prices, 26 Dec 2026) puts one more map on the plan. A map's plan is always its owner's; maps shared with you are free.
- An unpaid map locks (viewable and shareable, no new photos) and is never deleted. A map handed over gets 60 days' grace.
- 5 editors a map (co-owners counted apart), 20 people a trip.
- An owner can hand a map to someone; an admin can when the owner can't (a death, a lost email).
- A deleted map waits 30 days in a bin, where it can be restored (14 Dec 2026).

### Ads by tier

Partner offer cards in our own look: plain links through `/go/:offerId`, no scripts, no tracking, labelled "Ad". In galleries (every 12 photos on Economy maps, every 24 for non-paying viewers of Business maps, none on First Class), one at a slideshow's end and two on each country page. Paying members never see them. Views and clicks are counted per day and placement only, never per person, on the admin's Ad Analytics page (19 Dec 2026). Example offers from fictional partners until real ones join.

### Travel Desk

A button that opens partner offers when asked (trips, a country's ticket, country pages), on every plan. First Class's promise is worded for it: "No adverts in your albums or on your shared maps. Travel offers only when you ask for them."

### Payments

Stripe Checkout, the billing portal and the webhook; extra maps are a quantity on the same subscription. A full refund within 14 days of the first payment, none after; cancelling ends the plan at the end of the paid period. UK VAT: not registered until turnover reaches £90,000 (the user, 29 Nov 2026); EU VAT is still open (WAITING-ON-YOU.md).

- **Free trials (jobs 1 and 12):** 30 days of Business or First Class, each plan once, with a card; charged when it ends unless cancelled, with reminders 7 days and 1 day before.
- **Choosing a plan at sign-up (25 Dec 2026):** straight after the sign-up page, `/welcome/plan` offers Economy, Business and First Class as tickets; a trial or a plan goes on to Stripe and back to the map's setup, before the email is verified (paying needs no verified email). A plan picked on the Pricing page is carried through.
- **The upgrade dialog (job 2)** opens at every plan limit.
- **Founding members' price (job 14):** a quarter off for the first 250 paying members, kept while they keep paying.
- **The invite offer:** someone who signs up from an invite to a Business or First Class map gets that plan at half price for 3 months (the same saving off a year) if they subscribe within 7 days. Never on top of another offer.
- **Give a month, get a month:** each member's invite link gives a friend a month free, and the member a month when the friend first pays (up to 12 a year).
- **Gifts:** a year of Business or First Class, paid once and redeemed with a code.
- **Complimentary memberships:** given from the admin users page, 1 to 36 months.
- **Creators:** two years free; their followers get 2 months free with a card. **Creator payouts (job 6):** $5 for each follower who pays for Business, $10 for First Class, once past the refund window; `/admin/creators`.
- **Special offers (job 22, 17 Dec 2026):** emails to free members who opted in: 25% off for as long as they pay, 7 days to take it, at most every 90 days, and none until the founding places are gone.

## Couples and families

- One login per person, never shared. Roles: viewer, editor, co-owner, owner. A co-owner is someone the map is about (a partner, the other parent) and one of its travellers. They can do everything but delete the map, hand it over, pay for it or remove a co-owner.
- An invite by email signs the person up and verifies them in one step.
- One passport per map, never combined (the user, 29 Nov 2026), with a page for each traveller.

### Children and editors

Under 13: no account, but they can be travellers on a family map. 13 to 17: an account with a parent's or guardian's permission, so they can be editors; whoever adds one confirms that. Sign-up asks people to confirm they're 13 or over. Editors see everything, photo locations included. The ICO's Children's Code applies (private by default, locations for editors only, no nudging, no profiling); its self-assessment is on the launch checklist.

### Taking your travels with you

A grown-up child copies their share of the family map (by trip, by country or photo by photo) to their own map. Only the child can ask; the owner or a co-owner approves. The files are real copies, under the new map's plan limits. Hidden items and videos stay behind. It's in Settings, "This map", "Bring your travels" (19 Nov 2026).

## Features

### The map

- Country tickets; each country's own map with its 3D models; the country list with an A to Z; "Where have you been?" to tick many countries at once, each one celebrated in turn (22 Dec 2026).
- Strings tie each newly visited place to the one before it.
- Planned trips outlined dash-dot; a countdown tag to the next trip; "Where to go next".
- Single-key shortcuts (H, G, /, L, S, T, B, W, O, P, M, F, ?), with a switch to turn them off (13 Dec 2026).
- One loading screen (`MapLoading`) for the map and a country's map (14 Dec 2026).
- "This map can't be opened" has a look for each reason: an expired boarding pass, a departures board, a lost luggage tag.
- The sea moves in small steps and stands still under the menu bar's menus (13 Dec 2026, the scroll-freeze fix). The sun and moon were taken off (14 Dec 2026).
- Statistics: countries, share of the world, continents, distance (kilometres or miles by the map's home, with comparisons like "once round the world"), days away, the longest trip, the share of life spent away, the UN's 193 and the capitals.
- A Feedback stamp, read on `/admin/feedback`.

### Little 3D landmark models

Cartoony toy models on grass tiles, made in Blender from scripts (`images/src/models/<id>/`) and turned into the maps' pictures by `images/src/tools/landmark-models.mjs`. Every country's own map has at least one; where two would overlap, the more famous shows. Not on the world map (the user: only when zoomed in really far, later).

### Photos

- Three files each: a thumbnail, a display copy, and the print copy (Economy) or the original (paid plans), made in the browser. JPEG, PNG or WebP only.
- The photo album shows the newest, by date taken, by country, by trip or as folders, and searches by tag.
- **Tags (job 11, 15 Dec 2026):** up to 20 on each photo or video, searchable with places, trips and years.
- **The photo scan (job 17, `/scan`):** reads a folder's dates and GPS in the browser, colours in the countries and trips, then offers the uploads.
- Importing from Polarsteps (`/import`).
- "Print or download": a zip made in the browser, then a print partner's link.

### Photos organised by date, country and trip

Built 15 Dec 2026: the album's views (above), a country's trip albums on its ticket, photos ticked for a trip when uploaded in its days, and "Seen on this trip". The seed's traveller@gmail.com has a lot of travel to try it on.

### Videos (First Class)

Cloudflare Stream (16 Nov 2026): uploaded straight to Stream, converted so every browser plays it, played as HLS. Up to 3 minutes and 500 MB each, 20 per country. In galleries and slideshows, never in the passport.

### Printing

Version 1 is "Print or download" and a print partner's link. The site's own ordering is the print shop (job 20).

### The passport

A page per traveller, then a page per country in the order first visited, with its entry stamp and landmark stamps. A landmark is stamped by a confirmed photo or a "been here" tick. The landmarks are every UNESCO World Heritage Site plus well-known sights, each with a Commons photo and Wikipedia's words on its card. The cover follows the plan, its leather colour chosen per map. The bearer's request fills an empty right-hand page (17 Dec 2026). **The Wonders page** (`/wonders`, 15 Dec 2026): each landmark seen as a scrapbook page. **Pets** (1 Jan 2027, the user's wish): up to 5 a map on every plan, each on a page after the travellers' with its photo and a paw print where people sign; on the passport only (docs/API.md "Passport").

### Moments

Life events and notes on a country, landmark or spot ("Had a baby in Canada"), dated to the day, month or year. An exact pin is shown to viewers only if its owner says so. They appear in the timeline panel and as cards in slideshows. Free on every plan. Country notes stay beside them, and nobody else can reply.

### Friends challenges

- Badges and goals belong to a map; travel badges are also counted per traveller.
- Friends challenges are joined by link. Since **job 23** (20 Dec 2026) there are three kinds: counted from your map (countries, landmarks, capitals, One Shots, bucket list, flights, distance…, between dates or all time), your own results with a photo, and a list of things to do. Boards count themselves, award gold, silver and bronze, and wins earn badges.
- Vs mode compares up to 8 people over all time.
- Monthly photo themes were deleted (19 Dec 2026).

### Collecting

- **Life's One Shots** (24 Nov 2026): animals, nature's wonders, and journeys and feats, each tick with up to 5 photos.
- **Capital cities (job 19):** a checklist of 236, counted as "12 of 193".
- **Country collections:** bronze, silver and gold per country, and "You completed Iceland!" when every landmark is stamped.
- **The flight log:** a boarding pass's barcode read in the browser.

### A visited-country animation

The celebration screen (24 Nov 2026), a boarding pass since 22 Dec 2026, for a landmark stamped, a country marked, a One Shot, a bucket list tick or a place completed. The map reveal video (job 8) shows the map filling in. Still to do: the fill-in on the map itself (FEATURE-PLAN.md).

### A bucket list

Each map's own list in its own words (`/bucket-list`, 10 Dec 2026), ticked from the map as a moment with photos, with badges and a share picture.

### Sharing links: one share dialog and link previews

Built 29 Nov 2026. One link box (`ShareLinkBox`) and one dialog (`ShareCardDialog`) with a ready-made message and the ways to send it: WhatsApp, Telegram, Messenger, a text, email from the sender's own email app, Facebook, X, the share sheet, copy. **Link previews:** a pasted link shows its own title and picture (drawn on the server, `routes/previews.js`), sent to bots by `link-preview.php` on Apache.

### Keepsakes

- Share cards as a post or a story (job 7); "Your year in travel".
- A poster of the map. **Your map as a phone or desktop wallpaper** (job 7): 1,290 × 2,796 or 3,840 × 2,160.
- Postcards by link (26 Nov 2026).
- Slideshows of the world, a country or a trip; chosen photos by link (`/show/<code>`), saved by plan.
- **Videos for TikTok, Reels and Shorts (job 8):** the map reveal, a photo slideshow or the passport, made on the device, no music.
- "Guess where I was", a map on your website (`/embed/<code>`) and comparing two maps (`/compare`).

### Emails

"Welcome home" after a trip, "On this day", trial reminders and special offers, each switched off from the account page. Sent through Resend.

### Country pages: culture and seasons

`/countries` and `/countries/<slug>`: the poster, an overview, when to go (a 12-month strip), culture, practical facts, landmarks and the Travel Desk. Written for the site, never copied from Wikipedia or Wikivoyage, with no climate tables. Published in batches, only once the user has checked them. Twelve "Where to go in <month>" pages, each published only once checked and with at least three countries.

Travel by continent (26 Dec 2026): the index moved to `/travel` and shows a card per continent, each drawn from the map, so it loads no posters. Each continent has its own page of guides (`/travel/europe`), the guides moved to `/travel/<continent>/<slug>` (Antarctica's at `/travel/antarctica`), and the old `/countries` addresses redirect there.

### The daily landmark (job 16)

`/daily`: one model a day, the same for everyone, guess the country in six tries. No number on it since 19 Dec 2026; scores are kept in the browser.

### The print shop (job 20)

"Job 20, the print shop's own pages" (11 Dec 2026): `/shop` puts a photo from the device on a poster, framed poster, canvas, mug or postcard, priced from Printful's quote, paid through Stripe, sent to Printful once paid. 35% is left after costs, in the buyer's currency (job 5). Joining it to the map is still to do.

### Installable app

A PWA (16 Nov 2026) with a hand-written service worker. People's own data needs a connection; public pages and the site's code work offline. The site always says "no app": it's a website you add to your home screen. The real icons and a try on real phones are waiting.

### Admin

The overview (sign-ups, members, storage, the daily jobs), where sign-ups come from (job 3), paying members and trials (job 21), creators, gifts, feedback, the shop, travel offers and Ad Analytics.

### Getting the word out

The launch plan is in [launch/GO-LIVE.md](launch/GO-LIVE.md); what to say is in [business/SELLING-POINTS.md](business/SELLING-POINTS.md). Signed-out visitors to a shared map are asked to make their own, with a free month from the owner (job 3). Creators' posts are labelled "Ad" ([business/CREATOR-AGREEMENT.md](business/CREATOR-AGREEMENT.md)). Google Analytics runs only after cookie consent (job 4), and its events never carry ids or places.

## Jobs done

- 1 and 12: free trials, with a card.
- 2: the upgrade dialog at every limit.
- 3: where sign-ups come from; "Make your own map" on shared maps.
- 4: Google Analytics finished.
- 5: prices in each visitor's currency, the shop's too.
- 6: creator payouts.
- 7: story-shaped pictures and wallpapers.
- 8: videos for TikTok, Reels and Shorts.
- 11: photo tags and search.
- 14: the founding members' price.
- 15: what members say (the community count shows; quotes wait for real ones).
- 16: the daily landmark.
- 17: the photo scan from a folder.
- 19: the capital cities checklist.
- 20: the print shop's own pages.
- 21: the numbers that show whether the prices are right.
- 22: special offers for free members.
- 23: challenges for almost anything.

## Build status

When things came, newest first.

- **31 Dec 2026:** two-step sign-in: a code from an authenticator app after the password, with 10 backup codes; any member can turn it on from the account page, staff must have it for the admin pages, and a lost app is reset from the admin users page (the audit's SEC-3; docs/API.md "Two-step sign-in").
- **22 Dec 2026:** the celebration as a boarding pass; "Where have you been?" celebrates each country it adds; the flight log redrawn from the design lab (its numbers as ticket stubs, each flight a boarding pass, the plus beside "Flights taken", a stamp loader).
- **20 Dec:** challenges for almost anything (job 23).
- **19 Dec:** prices in five currencies (job 5); the yearly price shown first; price numbers on the admin overview (job 21); offer views and Ad Analytics; photo themes deleted; the daily landmark's number gone.
- **17 Dec:** special offers (job 22); the passport's bearer's request.
- **13 to 15 Dec:** keyboard shortcuts, the country list's A to Z, the stepped sea, the map bin, one loading screen, the sun and moon taken off, the Wonders page, tags and search (job 11), photos by date, country and trip, a card for every landmark, "You completed <country>!".
- **7 to 11 Dec:** jobs 1 to 4, 6 to 8, 12, 14 to 17, 19 and 20; the bucket list; the "can't be opened" screens.
- **3 Dec:** the Christmas map style; the FAQ redone.
- **29 Nov:** the share dialog and link previews; a passport page per traveller; the turning globe home page.
- **25 to 27 Nov:** postcards, passport cover colours and traveller pages, sharing a badge, chosen-photo slideshows, Vs mode, the admin overview, the embed, the guess game, the flight log, "Welcome home", feedback.
- **22 to 24 Nov:** the poster, "Where to go next", the countdown, comparing maps, the 3D models, "Where have you been?", planned trips on the map, strings, the celebration screen, country collections, Life's One Shots, the supporter badge, the UN's 193, kilometres or miles, a shorter toolbar, the demo couple's travels in the seeds.
- **21 Nov:** map designs; share cards, the year in travel and gifts; the Polarsteps import; "been here" ticks and "On this day" emails; richer stats; give a month, get a month.
- **19 Nov:** couples and families (co-owners, 3 free maps, 5 editors, the invite offer); taking your travels with you.
- **14 to 16 Nov:** the plan agreed, then the three plans with Stripe, extra maps and limits, complimentary memberships, transfers, the passport with the World Heritage Sites, slideshows, badges and goals, creator codes, ads and the Travel Desk, videos, the installable app, "Download my data", print or download, friends challenges, the first country guides and month pages, moments with pins.

## Decisions that still stand

- Never "app": a website you add to your home screen.
- Not a social network: no followers, likes, public profiles or replies. Private until you share.
- Pictures on a map's design: nobody looks at people's maps; the site acts only when told about something illegal (as for photos on share links).
- Email shares go from the sender's own email app, never sent by us.
- No music in videos or slideshows (licences).
- No waiting list (the user, 10 Dec 2026).
- No Ctrl shortcuts on the map: browsers keep Ctrl+T, N, W, H and G.
