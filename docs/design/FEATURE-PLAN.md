# My Planet View: feature plan

What's still to build or decide: what's left of features already built, the ideas not built yet, the open decisions and the risks. An idea agreed becomes a job on [todo.md](../todo.md), with its plan there. When something here is built, its entry moves to [HISTORY.md](../history/HISTORY.md).

Everything built is in [HISTORY.md](HISTORY.md): the build log, the plans and decisions the features were built from (the tiers, ads, the passport, moments, sharing links and the rest) and the ideas built. Code and docs that cite this file's old sections ("FEATURE-PLAN.md, "Ads by tier"") find them there under the same headings. How the site works now is [design/site-design.md](design/site-design.md) and [API.md](API.md); what to say about it, [business/SELLING-POINTS.md](business/SELLING-POINTS.md); the launch and the year after it, [launch/GO-LIVE.md](launch/GO-LIVE.md).

Last updated: 10 December 2026.

## Left from features already built

- **The visited-country animation on the map itself:** a country marked visited or lived in fills in with its colour (or is scratched off) and its star sticker is pressed on like a stamp, a plain change with reduced motion. ("Where have you been?" celebrates each country it adds in turn since 22 Dec 2026, the user's choice, instead of one summary screen.) The celebration screen and the map reveal video are built (HISTORY.md, "A visited-country animation").
- **The 3D landmark models on the world map,** once zoomed in really far (the user's wish: not before), and perhaps on the landmark cards and passport stamps.
- **Collector's counts:** the Travelers' Century Club's 330 places and NomadMania's regions, once each says we may use its list. The UN's 193 are built.
- **Capital cities:** Israel's, Palestine's and Western Sahara's wait on the guides' wording (WAITING-ON-YOU.md, proofreading).
- **The passport's travellers page:** a count of countries for each traveller, and a photo uploaded just for the passport (today it's one of the map's photos).
- **Life's One Shots:** a photo per traveller on a family's map, and the share picture of the lists using your own photos (drawing the private bucket's photos on a canvas needs its CORS checked for real first).
- **Vs mode:** the travellers of a family's map against each other, inviting by email, and the starter removing someone. **Friends challenges:** inviting by email, and the starter removing someone.
- **Creators:** a page of their own, with their code's sign-ups, free months, paying followers and payouts (the payouts are built, job 6; the admin's promo codes page has the counts).
- **Travel videos:** the turning 3D models in a video, and music (none for now, for the licences).
- **Print or download:** picking photos for a print order from a gallery, rather than a whole country or trip; videos as MP4 downloads from Mux (static renditions, at a cost), if people ask.
- **Say what Economy does with originals on the Pricing page:** "Business keeps your original photos, as you took them". The uploader's and "Print or download"'s notes are built.
- **The "This map can't be opened" screen:** ideas not used yet (its three looks are built: the expired boarding pass, the lost luggage tag and the departures board):
  - a red rubber stamp slammed across the card at a tilt, "ENTRY REFUSED" or "RETURN TO SENDER", with the celebration's `stamp-slam` (motion-safe only);
  - the loading screen's stamps behind it, still and faded, on the navy the other atlas pages have;
  - something to do instead of a dead end: a random country's poster with "While you're here: where next?".
- **Children:** child logins a parent creates and manages, without an email address, if asked for.
- **Storage:** R2's Infrequent Access class ($0.01 per GB a month) for originals, which are rarely opened. It adds a fee each time a file is read and bills each file for at least 30 days.

## Ideas not built yet

From the talks on what else could compete (21 and 22 Nov 2026), a look at the competition (23 Nov 2026), the talk on reaching 1,000 paying members (7 Dec 2026) and the user's own additions. The ones being built as jobs say so; the rest wait for the user's go-ahead.

**The short list** (moved from todo.md, 26 Dec 2026; none agreed or scheduled):

**The map's look**
- Quick colour options for the map's countries: Scandi soft and Sunset first, picked in one press ("Quick colour options for the map's countries"; pictures in `Design Files/MyPlanetView/Quick map colours/`).

**Selling and keeping members**
- Count who reaches a limit: the admin overview counts the free accounts that hit a plan limit, and how many then paid.
- More of our own cards in the gallery's empty ad slots (the founding members' card is built): "No ads with Business", a gift year, the print shop or the poster.
- Selling the gallery's ad space to anyone who pays (affiliates kept for the Travel Desk): count how often each card is seen, a report for the advertiser, a page with the prices, and an agreement ([business/ADS-AND-AFFILIATES.md](../business/ADS-AND-AFFILIATES.md) section 4).
- The Pricing page saying "Business keeps your original photos, as you took them".
- A creator's own page: their code's sign-ups, free months, paying followers and payouts.
- R2's cheaper Infrequent Access storage for originals, which are rarely opened.
- An unlimited plan above First Class, or First Class with no photo cap and storage sold as an add-on.
- Gift codes in bulk for travel agents, tour operators and wedding planners.
- Flight deals for your "want to go" countries, a monthly email through a flights affiliate.
- Reviews collected on the site, every one shown, so review markup could earn stars in search (below).
- Sponsored challenges paid for by tourism boards.
- A honeymoon fund on a couple's planned trip.

**Sharing**
- Share links that stop working on a date, or ask for a password.
- A travel goals card ("My travel goals for 2027") and a countdown card ("23 days until Japan"), in the story shape too.
- Your life in travel by age ("20 countries by 30"), as a chart and a share card.
- A fly-through video of a trip or a year.
- The travel videos with the turning 3D models, and music.
- A map made as a present: children build their parents' map, then hand it over.

**The map**
- The visited-country animation on the map itself (the country filling in, its star pressed on), and one summary screen after "Where have you been?".
- The 3D models on the world map when zoomed in really far; the hidden ones on the country maps once zoomed in far enough not to overlap; perhaps on the landmark cards and passport stamps.
- Christmas map extras: a bow instead of the star; the poster, share card and year recap in a Christmas look; snow "pillows" on each country, if they can be made fast; other seasons later.
- Photos on the country maps: a photo's location marks its state, and shows as a dot (editors only).

**Photos, trips and keepsakes**
- Photo albums by place inside a country, so Bali's photos aren't just Indonesia's: by state or province, by town, or the pins as albums (below).
- A pin's visit on a trip, its photos joining the trip.
- "How your photos are organised" in the photo album's empty state or the tips (the FAQ answer is built).
- A photo with no position taking the country of its trip's stop that day.
- A note when a photo's trip never went to its country, offering to add the stop.
- A trip's photos by day, beside its moments.
- More in the "Plan a trip" panel (a panel of its own since 15 Dec 2026, with room to spare; it asks only the name, dates and who's going, then opens the trip page): the stops added there, so a trip is planned in one place, and under each place when to go, from its country guide's best months. Your call on these or others.
- Copy or move photos between maps you own.
- Picking photos from a gallery for a print order, and videos as MP4 downloads if people ask.
- Time capsules: a note sealed on the map until a date.
- Then and now: two photos of one spot years apart, with a slider between them.
- Write my trip's story: an AI draft from the stops, dates and moments.
- A legacy contact, and memorial maps.
- A calendar feed of planned trips.
- Life's One Shots: a photo per traveller on a family's map, and the lists' share picture using your own photos.
- The passport's travellers page: countries per traveller, and a photo uploaded just for it.

**Collecting and counting**
- National parks as a collection, the US's 63 first.
- The Travelers' Century Club's 330 and NomadMania's regions as counts, once they say we may.
- The bucket list's maybe ideas (below, "A bucket list").
- Vs mode: a family map's travellers against each other, inviting by email, and the starter removing someone.
- Friends challenges: inviting by email, and the starter removing someone.
- Editors seeing who else has access to a map.
- Child logins a parent manages, with no email address, if asked for.

**Bringing travels in**
- Import from Google Maps Timeline.
- Switch from other map apps: Visited, Been, or a pasted list of countries.
- The photo scan of a whole photo library, beyond job 17's folder.
- The photo scan on phones, once we've checked what each phone's photo picker keeps of the location.
- The photo scan suggesting trips from photos close together in time.
- Other languages: Spanish, French, German and Dutch.

**The look**
- The "This map can't be opened" screen's look for a map not found: the lost luggage tag, to judge (a dev page for each of its three reasons: `/dev/map-error/session`, `/not-found`, `/offline`; the boarding pass and the departures board are liked; more ideas in below, "Left from features already built").
- Ivory cards on the atlas pages, or your own direction: keep the blue page and change the bar's and footer's colours.
- An animated world map on the home page (from before the globe; you mentioned "that humming bird").

**Things to sell** ([business/PRINT-SHOP.md](../business/PRINT-SHOP.md))
- Later in the print shop (job 20, after the poster, postcards and photo products): prints of the country posters, photo books (Gelato), a child's travel book, and the map on a tote bag or fridge magnet.
- A logo shop, which needs a simple one-colour mark first.
- Scratch-off maps with no stock: an affiliate link, a dropshipper, or our own printed poster of your map.

**Getting the word out** (GO-LIVE sections 8 and 10)
- A beta group of 50 to 100 people with First Class free, four weeks before launch. It also gives the Pricing and home pages their quotes: each one's words, first name, where they're from and plan go in `client/src/utils/data/membersSayData.js` with the day and way they said yes (the file says how). Nothing shows until there's one.
- Instagram's "Add Yours" sticker: "How many countries have you been to?" with the story card.
- Free printable checklists for Pinterest: every country, the US states, the World Heritage Sites.
- A yearly travel report from all maps, with nobody named (needs a line in the privacy policy first).
- A short email each week to travel agents and wedding planners, once bulk gift codes are built.
- Guest spots on travel podcasts and indie-founder podcasts.
- Seasonal pushes: Valentine's Day, Mother's and Father's Day, World Heritage Day, Black Friday.

**Quick**
- **The home page's top on a phone, less blue** (25 Dec 2026, the user: "its all a bit blue heavy and boring on phones", as a phone's first screen shows only the words and tickets, the photos further down; Claude's ideas, none picked yet):
  - **built** (25 Dec 2026, the user's pick: components/home/HomeHero.jsx `TitlePrints`): two tilted travel prints beside the title on phones and tablets (at first the Pyramids of Giza and Mont-Saint-Michel; now, the user's picks, Bangkok's Wat Mangkon Kamalawat at Chinese New Year and the Iguaçu Falls, Bangkok's stamp only where it's alone), cut by the screen's edge on a phone, Bangkok alone under 390px, none under 360px;
  - **built** (25 Dec 2026, the user's wish: "try colouring in a few countries", then the user's additions and changes): seventeen countries, the page's own and a few the user named, faintly filled in on the background map in the map's visited colours (scripts/generate-home-world.mjs `HOME_VISITED`); still open: filling them in one by one (the animated world map idea below);
  - two of the coloured city stamps pressed on the navy beside the title or the tickets, as the photo spread has;
  - cream tickets with navy words on a phone, so they stand out from the navy;
  - the photo spread moved up between the words and the tickets (the photos on the first screen, but the buttons pushed below it);
  - the three tickets as three small round stamps in a row, so the buttons and the top of the photo spread fit on the first screen.
- **Quick colour options for the map's countries** (23 Dec 2026, the user's wish: "store 11 and 14 as potential quick colour options for users to switch to. dont install that now"): a few ready-made sets of the seven country colours (`--map-visit-1` to `-7`) and their edge (`--map-land-edge`) that a member picks in one press, beside the World style's own. The first two, from the country colour tests, with pictures in `Design Files/MyPlanetView/Quick map colours/`:
  - Scandi soft: `#ffe8a3`, `#a8e6cf`, `#ffc3a0`, `#ffb7c5`, `#d4f0b0`, `#cdb4db`, `#fde2b8`, white edges;
  - Sunset: `#ffcf70`, `#ff9a76`, `#f67280`, `#c06c84`, `#f8b195`, `#ffd3b6`, `#e9a6a6`, slate blue edges (`#355c7d`).
  - Bold ("promo", 23 Dec 2026, the user's pick of the country colour tests, "05f"; worn for the promo photos): `#f5d90a`, `#12a594`, `#e07b39`, `#f2545b`, `#5fae4e`, `#9d8ac7`, `#e26fae`, navy edges (`#0b2240`), with 11 countries in other colours than the World style's own. Already a whole set in `client/scripts/countryColourSets.mjs` beside "classic" (today's look), worn with `node scripts/swap-country-colours.mjs promo|classic`; pictures in `Design Files/MyPlanetView/Page Images/Country colour finalists/`.
  Never red or burgundy edges (the user's rule). Not for the World style's own colours, which stay bold and of mixed families (the user: "no to pale colours like these or all in a theme of colours like the sunset one").
- **Seasonal pushes:** Valentine's Day (a couple's poster, a gift year) and Mother's and Father's Day (a family's poster); marketing on what's built.
- **Share links that expire or need a word** (23 Nov 2026, from a look at the competition and thinking wider): a map's or trip's link that stops working on a date, or asks for a word first; Polarsteps' summer 2026 release made privacy a selling point.
- **Your life in travel by age** (23 Nov 2026, from a look at the competition and thinking wider): a chart of countries by the age you first went ("20 countries by 30"), from first visits and a traveller's birth date, side by side for a couple; as a share card too.
- **A calendar feed** (23 Nov 2026, from a look at the competition and thinking wider): planned trips in Google or Apple Calendar through a private ICS link, so the countdown lives where people look.
- **"How your photos are organised" on the photo album** (15 Dec 2026, Claude's suggestion; the FAQ answer was built the same day, docs/HISTORY.md "Photos organised by date, country and trip"): one photo, three facts (when it was taken, where, which trip), and every album a view of them, said in the photo album's empty state or the tips too.
- **A pin's visit on a trip** (15 Dec 2026, Claude's suggestion when the user asked whether landmark and pin photos can be on a trip): a pin's visit has a date and photos but no trip. Let a visit name one of the map's trips (the one covering its day suggested), and offer to put its photos on that trip too.
- **A photo on a trip that never went there** (15 Dec 2026, the same talk): a photo's trip and its country aren't checked against each other, so a photo of Rome can sit on a trip whose only stop is Paris. When they differ, say so in the photo's edit form and offer to add the country as a stop.
- **The hidden landmark models when zoomed in** (25 Nov 2026, from the user's question "why are 211 hidden?"): the models kept off a country map (`onMap: false`, as their picture overlaps a more famous one's in the opening view) drawn once the map is zoomed in far enough that they no longer overlap, as small places' names appear by zoom. Check the overlaps again after the HQ remake: its pictures are shaped differently.
- **Ivory cards on the atlas pages** (3 Dec 2026, Claude's suggestion when the user found the atlas look too blue; 4 Dec 2026, the user: likes it, may come back to it later): the cards (the boarding pass, `PaperCard`, `PageTitleCard`) as clean ivory paper with navy lettering, a deeper gold for edges and small print, and the burgundy button, on the navy, so a card looks like a postcard on a dark desk. Mocked up on the contact page: the user's `Design Files/MyPlanetView/My Planet View contact colours` folder, with the CSS that drew it (`1-ivory-cards.css`). A big job: every card, dialog and form on the atlas pages changes, and their contrast needs checking again. Turned down the same day: the navy cards on a chestnut ground (the user: "hate chestnut") or a bottle-green one. The user's own direction instead: keep the blue page and change the bar's and footer's colours.
- **A link-in-bio address** (7 Dec 2026, Claude's suggestion while talking over the goal of 1,000 paying members): `myplanetview.me/@name`, a short public address for a map that's shared by link, made for Instagram and TikTok bios: the map, its counts and "Make your own map". People already put their country count in their bios, and apps such as Globe exist only to make that link. Builds on the share link (`/shared/:code`), with a chosen name in place of the code. **The plan: [todo.md](../todo.md) job 3.**
- **Prices in the visitor's own money** (7 Dec 2026; the user: "worldwide always"): the site charges and shows pounds only. Stripe's Adaptive Pricing shows Checkout in the customer's currency and covers new subscriptions (a Dashboard setting; the customer pays about 2 to 4% for the conversion; Stripe's test over 1.5M subscription checkouts reported 17.7% more lifetime value per subscription). Check it works with the free month's trial and the invite offer's coupon. Then the Pricing page in the visitor's currency too, as an estimate from the same rates. **Decided 7 Dec 2026 (the user):** our own round prices in each currency instead (Stripe's `currency_options` on each price, not Adaptive Pricing), chosen by where the visitor is, with a currency picker on the Pricing page. **The plan: [HISTORY.md](HISTORY.md) job 5.**
- **The yearly price first** (7 Dec 2026, the talk on reaching 1,000 paying members): the Pricing page shows the monthly price big and the yearly one under it, and the account page's choice starts on monthly (`AccountPlanSection`, `ExtraMapDialog`). Show the yearly price as a month ("£4.00 a month, paid yearly") with "about four months free" (15 Dec 2026: the new prices), and start the choice on yearly. Yearly members leave less often, which matters for keeping 1,000.
- **Our own cards in the gallery's ad slots until advertisers join** (19 Dec 2026, Claude's suggestion when the user asked about ads in the gallery): the gallery's ad slots (`PhotoGrid`'s offer slots, every 12 photos on Economy, and the slideshow's end card) stay empty until an offer is imported. Meanwhile each slot could show one of our own cards instead: "No ads with Business", a gift year, the print shop or the poster, in the offer card's look and marked as ours, never "Ad".
- **Selling the gallery's ad space directly** (19 Dec 2026, the user: "i thought the ads in the gallery were just supposed to be anyone we could get to pay us for ad space. the travel desk and stuff would be affiliates"): as built, the gallery cards, the slideshow's end card, the Travel Desk and the guides' cards all show the same travel offers (`AffiliateOffer`, each with its placements), and only affiliate partners are planned. An advertiser who pays for space can already be entered as an offer with only the `GALLERY` and `SLIDESHOW` placements: a picture, words, a link, its countries, start and end dates and a weight, with clicks counted per day. Missing for selling space: counting how often each card is seen (advertisers pay per thousand views), a report to send them, a page saying the space is for sale with its prices, and an advertiser's agreement (invoicing needs nothing built: Stripe's one-off invoices). Never anything about the person or their photos sent to the advertiser. The plan, the partners and the rules: [business/ADS-AND-AFFILIATES.md](business/ADS-AND-AFFILIATES.md).
- **Count who reaches a limit** (7 Dec 2026, the talk on reaching 1,000 paying members, on whether to lower Economy's 30 photos a country): the admin overview counts the free accounts that have hit a plan limit (a country's photos, saved slideshows, a locked postcard tab) in the last 30 days, and how many of them then paid. If few reach 30, a lower number won't sell more plans either. Fits beside the admin overview's "Where sign-ups come from" funnel (built, job 3).
- **Emails that keep people** (7 Dec 2026, Claude's suggestion when the user asked what else could help reach 1,000 paying members; the user: "we need a doc with email plan to get people to stay"): the plan is [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md), built as [todo.md](../todo.md) job 4.
- **Pause instead of cancel, and ask why** (7 Dec 2026, the talk on reaching 1,000 paying members; the user agreed members must be kept, and **agreed** this, 7 Dec 2026: "yes offer pause instead of cancel"): people travel in bursts. Before the cancel goes through, offer a pause of 1 to 3 months (Stripe can pause payments) or a move to yearly, and ask one question: why. A trial cancelled gets one offer to stay. In [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md) section 4, built as [todo.md](../todo.md) job 4.
- **Reviews collected on the site, for stars in search** (9 Dec 2026, Claude's suggestion when the user asked why the quotes have no review markup): members rate the site from their account page, and every review is shown, none picked out. Only then could review markup earn stars in Google (on the plans as a product, not the business: Google gives no stars to a business's reviews of itself on its own site, nor to reviews copied from Trustpilot). Check Google's review snippet rules at the time.
- **A travel goals card, and a countdown card** (7 Dec 2026, the talk on reaching 1,000 paying members): "My travel goals for 2027" from the wish list and planned trips, for January's posts, and "23 days until Japan" from the trip countdown; both in the story shape too (the share card's `format: 'story'`, built 10 Dec 2026).

**Medium**
- **Past daily landmarks, in the page** (26 Dec 2026, Claude's suggestion in the SEO review, `docs/seo/reports/2026-12-26.md` section 3): the daily landmark game's page lists the landmarks already played (name, country, a link to the country's guide when there is one), written in at build time, so the page has words of its own for search engines and the guides get links from it. Never today's; the player's own history stays as it is. The page's first render can't read the date (hydration), so the build fixes the list, and each build moves it on.
- **Import from Google Maps Timeline:** the Timeline export people can save from Google Maps on their phone (Google moved Timeline onto phones in 2024), read in the browser like the Polarsteps import: every country they've been to, with first-visit dates, in one go. A cheaper first step towards the photo scan. Check the file's format with a real export first.
- **Switch from other map apps:** bring a country list from Visited, Been or a pasted list of country names.
- **People on the map:** pins for where family and friends live ("Gran in Dublin"), so the map of a life includes its people.
- **A Schengen and visa days counter** (23 Nov 2026, from a look at the competition and thinking wider): TripScout counts visa days; with every trip now dated, the map can show the days used in Schengen's 90 in any 180 and other stay limits, from the trips' stops. Useful to long-term travellers and digital nomads.
- **A fog map style** (23 Nov 2026, from a look at the competition and thinking wider): TerraLumen's idea as one of our map styles: the world under cloud, cleared where you've been, so the map fills in as life goes on. Made for short videos.
- **Christmas map extras** (3 Dec 2026, left from the Christmas map, which is built): a bow in place of the star sticker on a wrapped place; the poster, share card and year recap in a Christmas look (they draw the World map's); lit "pillows" of snow, each country its own, if a way is found that keeps the map quick (a lighting filter took 5.5 s a frame); later seasons through the same `seasonStyle` columns.
- **Time capsules** (23 Nov 2026, from a look at the competition and thinking wider): a note (or a photo and a note) sealed on the map until a date: a trip's tenth anniversary, a child's 18th birthday. It opens in the "On this day" email and on the map that day.
- **Then and now** (23 Nov 2026, from a look at the competition and thinking wider): two photos of the same spot years apart, as a moment with a slider between them.
- **Flight deals for your "want to go" countries** (23 Nov 2026, from a look at the competition and thinking wider): a monthly email of cheap flights to the countries on your list, through a flights affiliate (as the Travel Desk is). Polarsteps added flight search in 2026; this earns from it without building a booking site.
- **Roots: where your family comes from** (23 Nov 2026, from a look at the competition and thinking wider): mark the countries your ancestors came from (by hand, or from an ancestry test's regions); heritage trips are a big reason people travel, and it belongs on the map of a life.
- **A map made as a present** (23 Nov 2026, from a look at the competition and thinking wider): children build the map of their parents' or grandparents' life (a 50th anniversary, a retirement), then hand it over (the transfer is built) with the poster. A seasonal push in its own right.
- **A legacy contact and memorial maps** (23 Nov 2026, from a look at the competition and thinking wider): name someone to receive your maps when you die, and keep a map as a memorial of a life, shared with family. Handled with care, it's the clearest proof that this is the map of a whole life.
- **A photo with no position placed by its trip** (23 Nov 2026, the user's question about uploading a phone's folder; what's left of "Photos sorted by date into trips", whose trip ticks at upload and in the folder scan were built 15 Dec 2026, docs/HISTORY.md "Photos organised by date, country and trip"): phone browsers often hand over photos without GPS (Android 13+'s photo picker removes it; an iPhone's picker has a Location switch under Options), but the date survives. Such a photo could take the country of the trip's stop on its day, instead of going to "Unplaced photos". Catches (Claude): a photo with no date (screenshots, pictures sent through chat apps) matches nothing; a trip needs dates to match.
- **Photos on the country maps** (23 Nov 2026, the user's question): a photo's GPS marks its state or province visited, and shows the photo as a dot on the country map (editors only, as positions are private).
- **Photo albums by place inside a country** (15 Dec 2026, the user: "Countries are big. How about by location. Make a small album for city or region. Like how im in bali and wouldnt want all the images looking like they are generally Indonesia"). Today every photo has one country: a photo taken in Bali lands in Indonesia's gallery, and Bali's ticket only says "Part of Indonesia", although Bali is a place on the map (region `XB`) and a province on Indonesia's own map (`ID-BA`). Three ways, Claude's suggestions; the user hasn't chosen:
  - **By state or province, automatically:** a photo with a location falls in its state on the country's own map (the shapes exist for every country), so a country's gallery shows sections ("Bali · 40", "Java · 12", "Elsewhere in Indonesia"), and a region's ticket (Bali, Hawaii, Tasmania…) shows its own photos instead of "Part of …". Catch: some maps are cut finer than wanted (the UK's by council area, so London is its boroughs), and big states (California) stay big. Claude's pick, with pins on top for cities.
  - **By town, automatically:** a free list of the world's towns (GeoNames' towns over 15,000 people, about 25,000, CC BY) in the site, each photo under its nearest town ("Ubud", "Seminyak"). The finest level; more work, and a photo in the countryside lands "near" somewhere.
  - **Your own place albums:** the country maps' pins (built: visits with up to 50 photos each) shown on the country's ticket as "Places", each with its photos. Nothing new to look up, nothing automatic.

  To decide with it: whether a photo with no location stays in the country's general section or the uploader asks which place it's from.
- **More in "Plan a trip"** (15 Dec 2026, Claude's suggestions when the user asked what to add to the new planning panel; the panel itself was built that day and holds the title, status, dates, who's going and notes, then makes the first stop when opened from a country):
  - **The stops in the panel:** add each place, with its own days, while planning, instead of only on the trip's page once it's made (today it makes one stop at most). Claude's pick, with the next one.
  - **Good to know, from the guides:** for each stop's country, when to go (the month ratings), the money, plugs, which side they drive on, the time and the emergency number, already in the country guides, shown as the trip is planned.
  - **Things to see:** pick the stops' landmarks (and bucket list items there) to see on the trip; once there, each is a tap to tick "Been here".
  - **A checklist:** to do before going (book the stay, visa, insurance, jabs) and a packing list, ticked off, shared with whoever is going.
  - **Where we're staying:** a stay for each stop (name, area, check-in and check-out), private like a moment's spot.
  - **Getting there:** the booked flights or trains with their days, which the countdown, the planned strings and, once flown, the flight log use.
  - **A budget:** a rough total, and what's been spent, in the traveller's own money.
- **The passport's empty page** (17 Dec 2026, the user: "ideas to fill the empty page on passports when opened on screen sizes that show 2 pages at once"; Claude's suggestions; the user chose the bearer's request, built the same day): on a wide screen the travellers' spread shows two people a spread, so a solo map, or a family with an odd number of travellers, has a blank right-hand page. On a phone each traveller has a page alone, so there's no gap there: anything with real content needs a page of its own on phones too, while decoration can be wide screens only.
  - **Observations** (Claude's pick): a real passport's endorsements page, typed entries each with a small official stamp, written from the map: firsts and feats, not the back page's totals ("First trip abroad: France, 2008", "Has lived in Sweden and the United Kingdom", "Crossed the Equator, 3 Mar 2014" from the One Shots, "Longest trip: 94 days", "Most visited: France, 4 trips", "Furthest from home: New Zealand"). Grows as they travel; the typewriter face Special Elite is already in the repo (the scrapbook page).
  - **The bearer's request: built** (17 Dec 2026, the user: "i like the bearers request"; docs/HISTORY.md "Build status"). The other ideas below stay for another time.
  - **Visas pending:** the planned trips as approved visa stickers ("Japan · valid from 1 Jun 2027") and the "want to go" places stamped "Pending", tying the passport to what's next.
  - **Security-print artwork:** the faint engraved scene real passports print on their pages, here a line engraving of the home or favourite country's landmark, or the world in the guilloche's ink with the places been to drawn in a deeper line. Decoration, so wide screens only.
  - **The travel class visa:** a foil visa sticker for the plan ("First Class · valid for life", "Member since 2026").
  - **Room for one more:** on a family map with an odd number of travellers, a blank data page in a dashed outline with "Add a traveller" for its editors (to Settings), while the map's kind has room.
- **A trip's photos by day** (23 Nov 2026; its days and events were built that day): the photos taken each day of a trip under that day, beside its moments.
- **An animated world map on the home page** (23 Nov 2026, the user's wish): countries filling in and star stickers popping on, as a sample traveller's map; loaded after the hero so the page stays fast, still with reduced motion. The user mentioned "that humming bird": ask which.
- **More for the scrapbook page** (15 Dec 2026; the page itself was built that day, docs/HISTORY.md "Build status"): Claude's suggestions not built with it: a share card with the model as its picture ("I've seen the Colosseum", and "25 wonders seen"); the page on share links too, as the passport is; links in from the statistics' "Landmarks been to" and a model's card (never a new toolbar stamp).
- **Scrapbook pages per country, with pages people add** (24 Dec 2026, the user's wish): today the scrapbook makes one page per landmark seen. Wanted instead: one page per country, made automatically, and left blank, when a country is marked as visited. Inside a country's section, people can add pages of their own for a landmark, a moment or a trip, so the scrapbook becomes what they want. Claude's suggestion: the country page isn't stored until someone adds something to it, so marking a country costs nothing. To decide: what a blank country page shows; who can add pages (by map role); what goes on an added page; whether plans cap pages.
- **More decorative postage stamps** (25 Dec 2026, the user: "we need ideas for more decorative stamps we need at least 25"; the four built are the mountains, balloon, star and camera scenes in components/scrapbook/art/StampScene.jsx, tonal scenes in the stamp's own deep shade, a stamp's words along the foot, never a country's name). Claude's 30, with their words; gold accents where the star has one. **All 30 built** (25 Dec 2026, the user: "do all 30": components/scrapbook/art/stampScenes/, their words in utils/scrapbook/stampScenes.js, every one in the postage stamps lab), and every stamp printed with one of thirteen textures (utils/scrapbook/stampModel.js `STAMP_TEXTURES`; the user: "cant just have these horizontal lines on everything"). Each country page's stamp has a scene picked for its country (the user: "yes pick a random one per country"; stampScenes.js `sceneForPlace`). The ideas:
  - by land and air: a steam train on a viaduct ("Rail post"); a propeller plane over a sea of clouds ("Air mail"); an airship passing the moon ("Par avion"); a seaplane landing in a bay ("Air mail"); a vintage car on a winding coast road ("Road trip"); a bicycle with a flower basket ("By bike"); a cable car over a valley ("Alpine post");
  - by sea: a lighthouse on rocks, its beam across the night ("Coast post"); a tall ship under full sail ("Sea mail"); an ocean liner with three funnels ("Bon voyage"); a whale's tail rising from the waves ("Ocean post"); a turtle over a coral reef ("Reef post"); a rowing boat on a still lake at dawn ("Postage");
  - nature: a palm island at sunset, a gold sun ("Island post"); desert dunes with a camel caravan ("Desert mail"); a waterfall in a gorge ("Postage"); a volcano island with a smoke plume ("Postage"); the northern lights over a snowy cabin ("Night post"); a tent and campfire under the stars ("Camp post"); a rainbow over rolling hills ("Postage");
  - seasons: snowy pines ("Winter post"); a blossom branch with a swallow ("Spring post"); a sunflower field ("Summer post"); an autumn lane of falling leaves ("Autumn post");
  - classic stamp pictures: a compass rose with a gold needle ("Postage"); a globe with its meridians ("World post"); a suitcase covered in travel labels ("Bon voyage"); an open passport full of stamps ("Postage"); a post horn with a ribbon ("Poste"); an old map with a dotted trail to a gold X ("Explorer").
- **Even more decorative postage stamps** (25 Dec 2026, the user: "we need more ideas for decorative stamps"; after the 34 built, in the same tonal style, each with its stamp words; a new scene joins the country pages' pick, stampScenes.js `sceneForPlace`). Claude's 30, and 8 changes to the stamp itself. **All built (25 Dec 2026, the user: "do all of them", then "do more of the different shape ones" and "use a few more of the decortive stamps")**: 64 scenes; 12 shapes (upright, wide, tall, square, triangle both ways, diamond, round, oval, hexagon, octagon, block of four), 57 of the scenes on a shaped one, the cut shapes' paper drawn round their perforations (`utils/scrapbook/stampOutlines.js`); overprints, cancellings, values and gold per scene (`SCENE_LOOKS`):
  - by land, sea and air: a paddle steamer on a wide river ("River post"); a tram climbing a hill street ("City post"); a camper van on a coast road ("Open road"); a gondola on a canal under a bridge at dusk ("Canal post"); a dog sled across snow under the stars ("Sled post"); a rocket rising past the moon ("Space post"); two yachts racing, sails full ("Regatta"); a carrier pigeon with a letter ("Pigeon post");
  - animals: penguins on an ice floe ("Ice post"); flamingos in a lagoon ("Lagoon post"); a hummingbird at a flower ("Garden post"); an owl on a branch under a full moon ("Night owl"); a giraffe beside an acacia at sunset ("Safari post"); an octopus and seahorses in a coral reef ("Deep sea"); a stork carrying an envelope ("Special delivery");
  - places: a windmill over rows of tulips ("Country post"); rice terraces at dawn ("Harvest"); paper lanterns strung across a night street ("Festival"); fireworks over a city's skyline ("Celebration"); a castle on a hill ("Castle post"); a suspension bridge in fog ("Crossing"); a harbour village of tall houses ("Harbour post"); a vineyard's rows at sunset ("Vintage"); an iceberg in a still sea ("Glacier post"); an observatory dome under a starry sky ("Star gazer");
  - classic things: a post box with letters ("Letter post"); an envelope with a wax seal ("Sealed"); a quill and an inkpot ("Letters"); a telescope and a sextant ("Navigator"); a ship in a bottle ("Keepsake");
  - the stamp itself: triangle stamps; diamond stamps (turned on a corner); round stamps; wide stamps for the panoramas (the bridge, the skyline, the terraces); a block of four, one picture across them; an overprint, a printed bar with "Air mail" or a year across the picture; a cancelled stamp, wavy lines and a ring postmark partly over it; and other values than 25 (5, 10, 50, 1½), with a gold-printed one now and then.
- **Copy or move photos between maps** (25 Nov 2026, the user's wish): travel copies (built 19 Nov) only take photos from a family's map to your own, with approval. Wanted: copy or move chosen photos between maps you own or co-own (no approval: you manage both), and copy to a map you edit (you could upload there anyway). Sending copies to someone else's map would be travel copies the other way round, approved by them. Reuses the travel copies' R2 copy, caps and `copiedFromId`. A move is a copy then a delete (a photo never changes map), so its theme entries, moment links, pin visits and stamp choices on the old map go; videos could move by changing their row alone, as Stream isn't keyed by map. To decide: a paid map's original copied onto an Economy map (Economy keeps a print copy instead; today's travel copies copy every size as it is). **Later** (the user, 26 Nov 2026: kept as a note for another time).
- **Friends: what's left after sending a trip** (25 Dec 2026, the user's idea: "Friends list. Approved people. Tag a friend in a photo. Say you're on a trip together. They just have to login and press accept and get a copy saved on their account"). The core is built: "Send a copy" on a trip (docs/API.md "Sending a trip"). Still ideas: a "your people" picker in that dialog, built from who you already share with (map and trip members, accepted invites), with no friend requests and no social list. Also photo tags ("who's in this photo"), to choose which photos go. Never searchable by name (email only), nothing public, declining is silent.
- **An unlimited plan** (25 Nov 2026, the user's wish: "a tier for adding any amount of anything"): a fourth plan above First Class (a name in the theme: "Private Jet"?), about twice its price: no photo cap per country, unlimited maps, no storage cap, under a fair-use line in the terms. The real cost is video (Cloudflare Stream bills stored minutes); photos are cheap on R2. Or instead: First Class with no photo cap, and storage sold as an add-on like extra maps. A top plan also makes First Class look the sensible choice.
- **Tags on photos and videos, and a search of them** (7 Dec 2026, the user's question: "should we add tags to images and videos? so people could search by tags for images that match a theme"): a search box on the photo album that finds photos by what the map already knows about them (country, landmark, trip, year, a moment's kind such as a safari, dive or beach day, a One Shot's animal, the caption's words, the monthly themes entered), plus tags an editor adds: free text with suggestions (sunset, food, beach, family…), on one photo in the viewer or on many at once in the album. The results feed what's made from photos: "Play these" as a slideshow, a shared slideshow, a postcard's "Your photo", and the monthly theme's photo picker (photos tagged with the theme's word first). Tags are the map's, seen by whoever can see the photo (never hidden ones by viewers), and go with "Your data" and travel copies. Labels read from the picture itself (on the device, or a paid service) only later, if people don't tag. Claude's suggestion: free on every plan, as it makes a big map more worth keeping. **The plan: [HISTORY.md](HISTORY.md) job 11** (7 Dec 2026, the user: tags in a menu of their own that opens, never taking room in a gallery; visitors search them too; only owners, co-owners and editors change them; talked over as it's built).
- **The Schengen counter as a public page** (7 Dec 2026, the talk on reaching 1,000 paying members; widening "A Schengen and visa days counter"): a free page with no sign-up counting the days used in any 180 from dates typed in; signing up keeps them as trips. The EU's new border checks keep it a common search for British, American and Australian travellers.
- **National parks as a collection** (7 Dec 2026, the talk on reaching 1,000 paying members): the US's 63 national parks as a ticked list with stamps and badges, a big hobby in America; other countries' parks later. Never use the name of the parks' own stamp-book programme.
- **Gift codes in bulk for businesses** (7 Dec 2026, the talk on reaching 1,000 paying members): travel agents, tour operators and wedding planners buy 10 to 500 years of Business or First Class at a lower price per code, to give their customers ("a year of your travel map with every honeymoon booked"). Every code redeemed is a paying member. A one-off Checkout with a quantity, the codes emailed as a list, and the admin's gifts page listing them.
- **A lifetime plan for the first members** (7 Dec 2026, the talk on reaching 1,000 paying members; to weigh against "A founding member's price", which the user agreed to on 7 Dec 2026; this one isn't decided): Business for life at one price (say £149), for the first 200 only. Money in hand early in the year, and each one counts as paying. The risk is storage for ever: photos only (cheap on R2), never videos.
- **Guides for Antarctica and the regions** (26 Dec 2026, the user's question: "and special regions like antartica?"): every country on the map has a guide (226), and Antarctica has had one since 26 Dec 2026 (a draft, at the user's word: "yes we need one for antartica"), but the other places that aren't countries have none: the North and South Poles and the two magnetic poles, and the regions that are part of a country (the Azores, Bali, the Galápagos Islands, Hawaii, New Caledonia, South Georgia and the South Sandwich Islands, Tasmania; the UK's four nations are in its guide). Claude's thoughts: the poles could share Antarctica's page; Bali, Hawaii and the Galápagos are searched for on their own ("best time to visit Bali"), so a guide each could bring visitors. The format is for countries: its facts (`FACT_FIELDS`: currency, languages, plugs, driving, time zones, emergency numbers, calling code) didn't fit Antarctica, whose guide gives most of them no Wikidata source and a note instead, and won't fit the poles; a region could take most of its country's.

**Big**
- **Photo scan:** reads the person's photo library and fills in the map from where the photos were taken: years of travel on the map in minutes. The strongest reason to sign up. A folder on a computer is built (`/scan`, job 17); still to come: phones (check what each one's photo picker keeps of the location) and a whole photo library.
- **Fly-through video:** the map flying through a trip or a year (Polarsteps' Trip Reels). Very shareable, heavy to build.
- **Other languages:** Spanish, French, German and Dutch.
- **A honeymoon fund on the couple's planned trip** (23 Nov 2026, from a look at the competition and thinking wider): guests give towards the couple's honeymoon (its stops, a night, an experience) through the site, with the trip's page as the registry; the couple's map then carries it. Like Honeyfund, but with the trip and the map. Takes a cut, through Stripe.
- **Write my trip's story** (23 Nov 2026, from a look at the competition and thinking wider): an AI draft of a trip's story from its stops, dates, photos' places and moments, for the photo book and the share text, edited by the person. Polarsteps has AI itineraries; this fits keepsakes, not planning.
- **Sponsored challenges** (23 Nov 2026, from a look at the competition and thinking wider): a tourism board pays for a challenge ("five of Portugal's World Heritage Sites this year") with a prize; the friends challenges and the landmark ticks are built.
- **A bucket list: the maybe ideas** (10 Dec 2026, Claude's ideas when the bucket list was agreed; the user isn't sure, so not built. The list itself is built: HISTORY.md, "A bucket list"):
  - each item for everyone on the map or named travellers ("Luka: see a volcano"), with "Me too", the ones everyone wants first (the old couple's idea);
  - an optional "by" date, or an age from the traveller's date of birth ("before I'm 40"); the top few as "Next up";
  - a starter list to pick from, so it never starts blank: the One Shots' catalogue and more experiences (a hot-air balloon, the Northern Lights, learning to dive); a One Shot's card with "Add to my bucket list";
  - "Where to go next" becoming the bucket list, with tabs "Things to do" and "Places" (the "want to go" countries), instead of a stamp of its own;
  - a planned trip's page and countdown saying what's on the list there ("While you're in Kenya: see a lion"); the Travel Desk offering tours that match an item (affiliate);
  - a picture "12 of 40 done on our bucket list", and the list on share links;
  - the photo album showing only the bucket list's photos, and "Play my bucket list", a slideshow of them;
  - the goals' list of countries is called a bucket list today (docs/API.md "Badges and goals"): give it another name.

**Things to sell**
- **Our own print shop, through Printful's API** (29 Nov 2026, the user's idea: they've used Printful on other sites to sell without buying stock, and want people to choose a base product and put their own picture on it, with the site taking a cut). Printful's usual store has fixed designs, but its API takes a print file for each order, so a customer's own picture can be printed. The rough shape:
  1. A "Make something" choice beside "Print or download" and in the poster dialog. You pick a product (poster, canvas, mug, jigsaw, tote, fridge magnet, cards) and what goes on it: your map's poster (its file is already made in the browser), one of your photos, a postcard, a share card.
  2. Printful's mockup API shows it on the product.
  3. You pay us with a one-off Stripe Checkout, as gifts are, at our own price.
  4. The webhook sends the order and its file to Printful, who print and post it and charge us their price and the postage. The difference is the cut.

  Nothing is bought ahead and there's no monthly fee. Printful also has an Embedded Design Maker to put on our own site (check it's open to the account), but our own picker fits the site's look and the pictures it already draws.
  - **Others with APIs:** Gelato (prints in 30+ countries, so cheaper postage, and has photo books, which Printful doesn't), Prodigi (UK, strong on prints and wall art) and Printify.
  - **A selling point for the paid plans:** Economy keeps a 2,400 px print copy (fine up to about A4 or a mug), while Business and First Class keep the originals, so big prints and canvases want a paid map.
  - **Only the customer's own pictures:** never the landmark photos from Commons, whose licences ask for credit and share-alike.
  - **To check first:** the terms (you own what you print, refunds and reprints for misprints), the privacy policy (a chosen photo goes to the printer), physical goods' VAT (docs/business/VAT.md, question 8), and the poster art's rights (the launch checklist) before the country posters go on products.

  It covers most of this list: the poster, prints of the country posters, the logo shop, printed postcards and the map on more things. **The plan: [PRINT-SHOP.md](business/PRINT-SHOP.md)** (29 Nov 2026, the user's request), built as job 20 (11 Dec 2026, [HISTORY.md](../history/HISTORY.md)).
  - **Ideas from the talk of 10 Dec 2026** (Claude's suggestions): send it as a gift (another address, a gift note, no prices in the parcel; the user, the same day: people abroad sending little travel gifts to their parents); "Get it printed" at the end of January's look-back and the year card; a country map poster (one country's own map with its states visited, from the country maps: US states posters sell well).
- **The map as a printed poster, printed and posted:** the print-ready file is built (22 Nov 2026); ordering it through the site needs a print partner.
- **Photo books** of a trip, a country, a year or a life.
- **A printed passport** with the stamps. Asked for again 25 Nov 2026 (the user: "get your passport made and printed"): the book as on screen (the chosen cover, the travellers page, every page and stamp) as a print-ready PDF made in the browser, as the poster is; first a PDF to print at home, then ordered through a print partner with an API. A real passport's 125 × 88 mm is an unusual size for print on demand: find who prints small stitched booklets. Clearly a keepsake: our own crest, never anything that could pass as ID; the landmark photos' credits on a page at the back. On the list of things to sell (the user, 26 Nov 2026).
- **Prints of the country posters,** once the rights to the art are checked.
- **A logo shop** through a print-on-demand printer. Needs a simple mark for merch (23 Nov 2026, the user's wish): the logo carries the name and fine detail, so a one-colour mark that works small and embroidered, such as the compass star or the passport crest.
- **Postcards from your photos:** a real printed postcard sent from one of your photos, through a print partner, as the posters will be.
- **A child's travel book:** their own passport (built on 21 Nov 2026) printed as a keepsake book with sticker sheets of their stamps.
- **Your map on more things** (23 Nov 2026, from a look at the competition and thinking wider): a jigsaw puzzle, a mug, a tote bag, a canvas, a fridge magnet with the map's QR code, through the same print-on-demand printer as the logo shop.
- **Scratch-off maps, with no stock** (7 Dec 2026, the user's question: "how do i sell scratch maps? ... i dont really want to buy stock of anything"). Print-on-demand printers don't do scratch-off foil, so three ways:
  - an affiliate link to someone else's scratch-off map (Amazon Associates or a maker's own programme; Luckies of London, who invented them in 2009, showed no programme when checked);
  - a dropshipper, who posts it for us (Spocket listed a scratch-off travel map at $20 with a suggested $32 when checked, 7 Dec 2026);
  - our own map, printed: the poster of your map through the print shop ([PRINT-SHOP.md](business/PRINT-SHOP.md)), which is yours where a scratch-off map is everyone's.

  Never call ours a "Scratch Map": it's Luckies' trademark.

## Open decisions

Still to decide (each is also in [WAITING-ON-YOU.md](WAITING-ON-YOU.md), with what the code does until then):
- **Partners:** which affiliate partners and which print partner.
- **VAT:** UK VAT decided (29 Nov 2026: not registered until £90,000 turnover). Still open: EU sales, handled yourself through the EU's non-Union OSS scheme or by a merchant of record.

## Risks

- **Small affiliate income at first.** Traffic has to come from the country pages, and SEO takes months.
- **Affiliate programmes may turn down a new site.** Apply once the first country pages are live.
- **The no-tracking promise is part of the pitch.** Adding an ad network script later would need a consent banner and would break that promise, so revisit the pitch before ever doing it.
- **Writing culture and seasons for ~200 countries is a lot of work,** and errors are public. Publish in checked batches, each page with a "last checked" date.
- **Video costs** grow with First Class use (Mux bills per minute stored, and per minute watched past 100,000 a month); each minute belongs to a paying member, but watch the bill.
- **Unlabelled influencer posts** are the site's problem as well as theirs. Make labelling part of every agreement.
- **VAT on EU sales** applies from the first sale. Sort it out before taking EU payments.
- **Friends challenges show counts to other people.** Keep them opt-in, counts only.
