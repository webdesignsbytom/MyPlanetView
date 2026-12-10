# My Planet View: feature plan

What comes after the port, and how it pays for itself. [SITE-DESIGN.md](SITE-DESIGN.md) records what is built; this file is what's planned. When a feature here is built, move its decisions into SITE-DESIGN.md.

Last updated: 19 November 2026.

## Build status

- **Built (10 Dec 2026, job 8):** videos for TikTok, Reels and Shorts: the statistics panel's "Make a video" makes a map reveal, a photo slideshow or the passport flicked through, upright, 10 to 30 seconds, no music, made on the device as an MP4 and shared with the phone's share sheet or saved (JOBS.md, "Done already"; docs/design/site-design.md "Travel videos").
- **Built (3 Dec 2026, the user's wish):** a Christmas map style, offered the whole of December and January: every country snow on a winter night's sea, the places visited wrapped in red Christmas paper with kraft-gold stripes, the places lived in in green, and "Switch it round" to wrap the places not been to instead; falling snow with the animated sea; the map's own style, visited colour and finish back in February, and the next year only if picked again; a "Try the Christmas theme" pop-up from 1 December, once a season. docs/API.md "Seasonal map styles", docs/SITE-DESIGN.md "Look". Not built: the ideas under "Christmas map extras" below.
- **Built (29 Nov 2026, the user's wish):** link previews: a share link pasted into WhatsApp, iMessage, Facebook and the rest shows its own title, words and picture (a map's places coloured on the world, a challenge's "Charlie challenges you"), for maps, trips, challenges, Vs mode, slideshows, postcards and guess games ("Sharing links" below; docs/API.md "Link previews").
- **Built (29 Nov 2026, the user's wish):** one share dialog for every link the site gives you to share: a ready-made message to change ("Charlie challenges you to … Try and beat Charlie"), then WhatsApp, Telegram, Messenger and a text on phones, email from your own email app, Facebook, X, the phone's share sheet and copying. It's the dialog that already shared pictures, opened from one shared link box that replaced nine separate ones ("Sharing links" below).
- **Built (26 Nov 2026, the user's wish):** postcards: "Send a postcard" on every place's ticket makes a card sent by a link of its own, never part of the map: the country's own card (its poster, its name in big lettering and its best-known 3D model) free on every plan, a landmark's (its photo and model) or one from your own photo on Business and First Class; four styles (Classic, Vintage, Airmail, Night), a message in handwriting, a perforated stamp with a postmark, and "To:" over decorative address lines; whoever opens the link turns it over and downloads both sides; the account page lists the cards sent (docs/API.md "Postcards"). **Redone 27 Nov 2026 (the user's wish: "a photo that covers the postcard ... a cool city photo, or a wilderness photo, or a famous landmark photo"):** the front is now a photo right across the card with the place's name in big block letters filled with it, "Greetings from" on a ribbon, as the old large-letter cards; the photos are the landmarks' Commons photos made card-sized (1,128), a city's or the wilderness's free on every plan, a landmark's or your own on Business and First Class, chosen in tabs.
- **Built (25 Nov 2026, the user's wish):** feedback from the map: a Feedback stamp in the toolbar for anyone signed in, a plain form (something not working, an idea, a question, something else) with an optional screenshot into the private bucket, and the admin's `/admin/feedback` page to read, move along, note and delete reports (docs/API.md "Feedback").
- **Built (23 Nov 2026, from the competition review's ideas, the user's choice):**
  - a map on your website: the share dialog's code for an `<iframe>` of `/embed/<code>`, with a "Made with My Planet View" link back (docs/API.md "A map on your website");
  - "Guess where I was": a game of a map's photos for friends, played by its link with no sign-in, scored by the server, with a leaderboard and a sign-up link (docs/API.md "Guess where I was");
  - the flight log: a boarding pass's barcode read in the browser (or its text pasted, or a flight typed) fills in the trip and its countries; flights, distance flown, airports collected as stamps (docs/API.md "Flights");
  - "Welcome home": every trip has its days; the day after one ends, an email and a tag on the map ask to share it (docs/API.md "Emails").
- **Built (16 Nov 2026):**
  - the three plans with Stripe (Checkout, plan changes, the billing portal, the webhook);
  - complimentary memberships, given from the admin users page;
  - one included map plus paid extra maps, with unpaid maps locked;
  - the per-map limits: photos per country, the Economy print copy, the storage safety net;
  - 10 editors per map and 20 people per trip;
  - transferring a map (owner and admin, with 60 days' grace);
  - the leaving choices;
  - the Pricing page and the account's "Your plan" card;
  - group trips' "Add to my map", moments with the timeline and map marks, and the country notes box (server, app, mock and tests);
  - the map data audit: ~300 missing islands and misplaced coasts from Natural Earth, and Andorra, Gibraltar and Kiribati (227 countries);
  - the country-page framework, and the first 20 guides, passed by the user and marked checked on 16 Nov (published with the next build);
  - the passport, with the 1,273 UNESCO World Heritage Sites loaded (1,366 landmarks since 23 Nov 2026); slideshows (worldwide, country, trip; by date taken or shuffled); site badges and personal goals; influencer codes (every follower's first two months free on the paid plan they choose, as a Stripe trial with a card; a month until 9 Dec 2026) and an admin page.

  The rules as built are in SITE-DESIGN.md ("Plans and limits") and API.md. Decisions waiting on the user are in [WAITING-ON-YOU.md](WAITING-ON-YOU.md).
- **Phase 1, the rest built (16 Nov 2026, evening):**
  - ads and the Travel Desk, with example offers (fictional partners) until real partners' offers are imported in the same file format;
  - First Class videos in Cloudflare Stream, end to end: the server, the app (a resumable upload straight to Stream, "Preparing…" until it's converted, HLS playback with hls.js where the browser has no HLS of its own), the mock and the tests;
  - the installable app, version 1 (online only);
  - "Download my data" on the account page (docs/API.md "Your data"), which the Pricing page promised;
  - a Wikimedia Commons photo for 1,364 of the 1,366 landmarks (23 Nov 2026; The Baths' download waits for a re-run, and Diy-Gid-Biy has no free photo).
- **Phase 2, started (16 Nov 2026, evening):** "Print or download", version 1 (see "Printing"; docs/API.md "Downloads"): a country's, a trip's or the whole map's best copies as a zip made in the browser, for editors, then the print partner's link, imported like any travel offer (an example printer until one is chosen). Monthly photo themes (see "Monthly photo themes"; docs/API.md "Photo themes"): the admin page, the albums in the badges panel, entering from the photo viewer and the theme badges, with an example year in development until the real one is written. Friends challenges (see "Friends challenges"; docs/API.md "Friends challenges"): start one, send its link, each friend picks the map that counts, a leaderboard of names and counts. Each plan's passport cover (16 Nov): the map owner's plan picks it. The next 20 country guides, drafted (16 Nov): the popular countries that have a poster (United Kingdom, Belgium, Austria, Czechia, Poland, Hungary, Denmark, Norway, Sweden, Finland, Malta, Cyprus, India, Indonesia, South Korea, China, South Africa, Kenya, Brazil, Argentina), waiting for the user's proofreading (WAITING-ON-YOU.md).
- **Phase 3, started (16 Nov 2026, night):** the twelve "Where to go in <month>" pages, as drafts until the user passes their introductions (see "Country pages"); per-traveller badges (see "Badges and goals"); moments on landmark cards and passport stamps, and as cards in the slideshows (see "Moments"); stamped landmarks gold on the map, and the stamp photo picker finding a landmark's photos placed in another country (see "The passport"); moments pinned to their exact spot, each pin shown to the people the map is shared with only when its owner says so (see "Moments").
- **Phase 1, what's left is the user's** (WAITING-ON-YOU.md, LAUNCH-CHECKLIST.md): joining the travel partners; the influencer outreach; the brand's icons; and trying everything for real (R2, Stream, Stripe, phones).
- **Couples and families (19 Nov 2026; see "Couples and families" below):** built the same day: the co-owner role, invites that sign people up and verify them in one step, editors down to 5 (server, app, mock and tests; docs/API.md "Co-owners"). Three free maps per account, each extra map paid for upgrading one (the owner chooses which), built the same evening (docs/API.md "Map limits"). The invite offer (half price for 3 months, the same saving off a year) too (docs/API.md "The invite offer"). The terms and Pricing page say so; someone qualified should read them before payments go live.

- **A map's own design (21 Nov 2026, the user's wish; docs/API.md "Map designs"):** other sites charge for map looks; here it's free on every plan, and it took the place of First Class's "extra map styles" (never built, so taken off the Pricing page). The owner (and co-owners) put a picture of theirs on the sea, one per map (a new one deletes the old), give any country its own colour, and pick the colours of the country names and grid lines in case their colours make them hard to read. One design per map, shown to everyone who opens it, share links too, in place of their own style. The user's view on offensive pictures: nobody looks at people's maps, and the people they show them to take that risk; the site's only duty is the one it has for photos on share links already (act when told about something illegal). Built the same day: server (`MapDesign`, migration `20261121120000_map_designs`), Settings' "How it looks", the mock and tests.

- **Share cards, your year in travel, and gifts (21 Nov 2026, the user's wish: the business review's sales ideas 3, 4 and 6, built before the Christmas season):** a share card of the map from the statistics panel (a picture made in the browser, for Instagram and WhatsApp); "Your year in travel", a year's slides ending on its share card, offered by a tag on the map in December and January (docs/API.md "Year in travel"); and gifts of a year of Business or First Class, paid once with Stripe, redeemed with a code for a complimentary year (docs/API.md "Gifts"). The terms gained a "Gifts" section (1.2.0, drafted: a refund within 14 days if not redeemed, no expiry, not for cash), to be reviewed with the rest of the payment terms.

- **Importing from Polarsteps (21 Nov 2026, the user's wish: the business review's "Build an importer"):** `/import` reads the person's own Polarsteps download in the browser (the zip, a file at a time, or the unzipped folder) and brings the chosen trips (with stops), their photos and each step's story (a moment) to a map, every item keyed so nothing comes twice (docs/API.md "Importing from Polarsteps"). The download's layout comes from open-source readers of it, as Polarsteps doesn't document it: try it with a real download before launch.

- **Collecting and "On this day" (21 Nov 2026, the user's wish: the business review's ideas 6 and 7):** a "been here" tick on every landmark (photo or not) makes each country's ticket a checklist and the statistics count "World Heritage Sites: 23 of 1,273" (docs/API.md "Collecting"); "On this day" emails send a photo taken on this day in an earlier year, at most once a week, with an unsubscribe link and one-click header, and the account page's "Emails we send" switches them off (docs/API.md "Emails").

- **Selling points, richer stats, family extras and give a month, get a month (21 Nov 2026, the user's wish, from "what else can we do to compete"):** the About, FAQ and Pricing pages say "no followers, no public profiles", "the map is the album", and how this differs from Polarsteps (named only in the FAQ and the Pricing page's import line; the home page is the poster alone, so its search description carries the first). The statistics add the share of the world's countries, days away and the distance on completed trips (home and back), and the place furthest from home, from a "Home" each map can set in Settings, else a traveller's birth country (docs/API.md "Stats"). Each traveller on a family's map has their own passport (their trips, photos and moments; "Whose passport"), moments gain "First trip" and "Anniversary", and a moment dated to the day comes round: a tag on the map that day, and the "On this day" email sends it before any photo (docs/API.md "Moments", "Emails"). Each member has an invite link: the friend's first month free, and the member's when the friend first pays, as Stripe credit or a month of Business, up to 12 a year (docs/API.md "Give a month, get a month"; the terms' "Invite a friend", 1.3.0).

- **A poster of the map, and "Where to go next" (22 Nov 2026, the user's wish, from the ideas list):** the statistics panel's "A poster of my map" makes a print-ready PNG in the browser (A4, A3, A2 or 70 × 50 cm, landscape, 300 dpi written into the file, or the most a phone's browser can draw; the map's name, its numbers, the countries coloured in and named, in "Blue sea" or "Old paper"), with the print partners' offers under it; nothing is sent anywhere. A new map tool, "Where to go next", lists the want-to-go countries good to visit this month, then the rest at their next best month, from the country guides' ratings.

- **The countdown to the next trip, and comparing maps (22 Nov 2026, the user's wish, from the ideas list):** the map shows a luggage tag counting down to its soonest planned trip up to a year ahead ("12 days until Japan in spring"), whether that month suits the trip's first country with a guide, the trip and the Travel Desk for it. `/compare` puts two maps the person can already open side by side (theirs, one shared with them, or a map's share link): the countries both have been to, only one, only the other, and both want to go to, with a picture of the world in three colours. From the statistics panel's "Compare with another map".
- **Little 3D landmark models, on the country maps (22 Nov 2026, the user's wish, from the ideas list):** a cartoony toy model on its own grass tile, standing on its real spot on a country's own map: Big Ben at Westminster, on the UK's map and England's, the Eiffel Tower on Paris, the Colosseum on Rome and the Statue of Liberty in New York Harbor, then the Taj Mahal, the Pyramids of Giza, the Sydney Opera House, Christ the Redeemer and the Great Wall, then Mount Fuji, the Parthenon, the Sagrada Família, Saint Basil's Cathedral and Chichén Itzá, then Machu Picchu, Angkor Wat, Petra, Neuschwanstein and Easter Island's moai, then Kinderdijk's windmills, Hagia Sophia, the CN Tower, Burj Khalifa and Marina Bay Sands, then Table Mountain, Borobudur, the Petronas Towers, the Tower of Belém and Ayutthaya, then Mount Kilimanjaro, Victoria Falls, Ha Long Bay, Bagan and Prague Castle, then the Cliffs of Moher, the Perito Moreno Glacier, Gyeongbokgung, Old Havana and Bryggen (22 Nov 2026, the user's wish), then a hundred more on 23 Nov 2026, a country each, then one for each of the 90 country maps that had none (229 in all, a model on every country map; the country map e2e test's `MORE_MODELS` and `LAST_MODELS` list them), the map opening with every model in view. 156 more, for countries that have one, joined them on 24 Nov 2026 (385 in all, 362 on the maps), and 200 more the same day, the next most popular landmarks' buildings, statues and structures (585 in all, 500 on the maps), then 200 more again, the famous buildings of cities that had a model and built World Heritage Sites (885 in all, 674 on the maps); where two would overlap in a map's opening view only the more famous shows (`"onMap": false` on the other, the user's decision). They're not on the world map: the user wants them there only when zoomed in really far, later. Each model is made in Blender from a script (`images/src/models/<id>/`, with a `model.json` giving its place and maps), every script sharing one look and scale (`images/src/models/toon.py`), and `node images/src/tools/landmark-models.mjs` turns the renders into the map's pictures (5 to 14 KB) and the list the country map draws.

- **"Where have you been?" (22 Nov 2026, the user's wish: optional, once the map first loads, not on the sign-up pages):** a new map offers, once per account, a dialog with every country by continent and a tick box each, so it starts full instead of empty; it can be skipped, and the country list's "Tick several countries" opens it any time after (docs/API.md "Countries visited").
- **Strings between countries (23 Nov 2026, the user's wish, from the ideas list):** red thread pin to pin like a corkboard map: a "Strings" tool with string mode (click two countries to tie one, click a string to take it off) and "Add strings automatically" (each trip's route, then the other places by first visit), the viewer's on/off switch, and the string's colour in the map design (docs/API.md "Strings").
- **Tips one at a time, "no app, no account", time away and a trip's days (23 Nov 2026, the user's choices from the ideas discussion):** the map's tips are cards with Previous and Next, a round stamp per tip and the arrow keys, with new tips (a country's own map, the tools, and for owners sharing with no app or account), and a "Tips" stamp in the toolbar and the phone's menu opens them any time. The About page's "How it works" gains a "Share it with a link" card, and the privacy points, the FAQ, the Pricing page, the home page's search description and the share dialog's link hint all say a link needs no app and no account. The statistics add the longest trip, the days away each year and in each country, and each traveller's days away (docs/API.md "Stats"); and, the same evening, the share of each traveller's life spent away, from an optional date of birth asked when people are added to a map (Settings), never at sign-up, seen by the map's editors only (docs/API.md "Travellers"). Also that evening (the user's decision: "both methods should get a stamp in the passport"), a landmark ticked "been here" stamps the passport like a confirmed photo, a stamp with "Been here" in its frame, and counts for the badges and goals (docs/API.md "Passport", "Collecting"). A trip's Moments card lists them day by day ("Day 3 · Friday 4 July 2025", with where the trip was that day), and moments gain a day's kinds: a safari, a hike or trek, a dive or snorkel, a tour or day trip, a meal to remember, a show, concert or festival, a beach day (docs/API.md "Moments").
- **The celebration screen (24 Nov 2026, the user's wish from the ideas discussion):** a landmark stamped in the passport for the first time, by a "been here" tick or a photo's landmark confirmed in the photo viewer, opens a celebration over the map: gold rays and stars bursting out, the landmark's little 3D model popping up (else the map's own photo, else its photo from Wikimedia Commons with its credit), and on a ticket its name, "Stamped in your passport" (and the country, when the tick put it on the map), the stamp itself as the passport draws it, how many of the country's landmarks the map has been to, "Open the passport" and "Carry on". A country marked visited or lived in from its ticket gets the same, with its poster and up to three of its models in front, and its entry or residence stamp. Never from the country list or "Where have you been?" (many at once), never on the trip page or a share link. Its "Don't show these again" box turns the viewer's setting `showCelebrations` off; Settings, Help, turns it back on (docs/API.md "Map settings"). The landmarks reply carries each one's Wikidata item, which is how a landmark finds its model (docs/API.md "Countries and landmarks"). Not built: the map's own fill-in animation and a summary screen after "Where have you been?" (Ideas, "A visited-country animation"). **Changed the same evening (the user's wishes):** a country's heading says "You visited France!" and its words name it; its picture is its outline (the main country alone, no little outlying islands) above its models, not the poster; "Open passport"; no "Don't show these again" box (Settings, Help, keeps the switch); it plays from the country list too; and a country newly marked visited or lived in by hand is dated today, so "First went" and the stamp show the day. **And (the user's wish):** a landmark ticked in a country not yet on the map plays the landmark's celebration, then the country's once it's closed; the country is dated today and tied by a string to the place visited before it, as one marked by hand.
- **Country collections (24 Nov 2026, the user's choice from the ideas discussion):** bronze, silver and gold per country (or UK nation on a map that splits the UK) for a quarter, half and all of its landmarks stamped in the passport, by photos or "been here" ticks; a small country has fewer tiers, so one stamp never earns two (one landmark: gold alone). Listed on the badges panel's suitcase under "Country collections", a row of medals per country started, announced like any badge ("New badge: Bronze for Malta."). Each country's best medal shares as a picture: the share card with the medal drawn big, the country, how many of its landmarks are stamped and the site's address. The World Heritage badges gain 50, 100 and 250 (docs/API.md "Badges and goals").
- **Life's One Shots (24 Nov 2026, the user's wish and name):** the animals section, the natural events tracker and special categories as one feature: three lists of things seen or done once in a lifetime, 80 animals, 32 of nature's wonders (volcanoes in, no disasters) and 43 great journeys and feats, each item with a credited photo from Wikimedia Commons and the places it's usually seen. A tick says when, where (marking the country visited), who on the map was there, one of the map's photos and a note; the flight log offers the equator, the Date Line and the polar circles its flights crossed. A toolbar tool, a section on each country's ticket (seen there, still to see), a first tick celebrated, badges (each list, the Big Five), a share card and "Your data". Not in the passport yet (the user's decision). (docs/API.md "Life's One Shots")
- **The supporter badge (24 Nov 2026, the user's choice from the ideas list):** a Business or First Class member's plan is on the banner of every map they own, stitched into its band under the name (27 Nov 2026, the user's wish: it hung below it), as a small leather tag cut from their passport's cover ("★ First Class member ★"), for everyone who opens it, share links too; it links to the Pricing page in a new tab, so every shared map shows off the paid plans. On by default (the user's decision); the owner turns it off in Settings, "Your supporter badge", for all their maps. It's the account's plan, so a free extra map shows it too. Wide screens only, where the banner shows (docs/API.md "The supporter badge").
- **Collector's counts: the UN's 193 (24 Nov 2026, the user's choice from the ideas list):** a counter in the statistics panel, "UN member states: 8 of 193", beside the map's own count of 226 places, with the ones still to go folded away; only a counter, the map and what's marked on it never change (the user's wish). The UK's nations, the regions, the Canaries, France's overseas departments and the Caribbean Netherlands count for their country; territories and places outside the UN for none (docs/API.md "Stats"). The Travelers' Century Club's 330 and NomadMania's regions wait on asking whether we may use their lists.
- **The distance travelled, fixed (24 Nov 2026, the user's report: a map of 12 countries said 3,500 km):** it counted only completed trips. Now each completed trip's route, plus home and back to every country visited or lived in that no completed trip reached, once a country (to the furthest of its places marked), never home's own (docs/API.md "Stats").
- **The passport in the order visited, and no photo picker (24 Nov 2026, the user's wishes):** its pages go by the first visit (the earlier of the first photo and "First went"; an undated place on the day it was marked; on one day in the order marked), so a country marked visited today is the last page, and the UK lived in since 1990 the first; and "Choose photo" is gone from the stamps (each shows its earliest photo, or one picked before then).
- **A string to each newly visited country (24 Nov 2026, the user's wish):** marking a country visited or lived in, on its ticket or the country list, with the strings shown, ties a string from the country visited just before it, in order of visit; strings can still be tied and taken off by hand (docs/API.md "Strings").
- **A shorter toolbar (24 Nov 2026, the user's choices from the discussion):** "Play my world" moved into the photo album (a button beside "Add photos", the slideshow playing over the album) and "Tips" into Settings, Help ("Show the tips"): an editor's bar went from 15 stamps to 13. Then "Strings" (the user: "just move the icon into countries list"): a "Strings" button in the country list opens the same Strings panel, its own menu, not merged: 12. Discussed and not done yet: Country list + Where to go next, Trips + Timeline, Badges and goals + Life's One Shots, Home into Your maps.
- **The demo couple's travels in both seeds (24 Nov 2026, the user's wish: "countries visited in a clear order seperated by a few weeks for each country ... full details for a member/s timeline data. all born dates and travel dates. add a few hertiage sites visited ... all the trip variations ... at least 15 countries"; the user chose both seeds, the main map full and the others small):** one history, `server/prisma/seed/data/demoTravels.js`, written by the server seed on "Sam & Alex's travels" and copied into mock mode for "Charlie & Alex's travels": 20 places on five continents, each first visited on its own day (a year off around the world in 2023–24, nine countries three weeks apart), 14 trips of every kind (one traveller only, a return visit, shared by link, active, planned with and without dates), both birth dates, 22 moments (births, wedding, the trips' days), 12 heritage sites ticked, 26 flights, the safari's One Shots and 19 strings in the order visited. Every seeded traveller has a birth date.
- **Kilometres or miles, and what a distance is like (24 Nov 2026, the user's wishes: "we need americans in miles always. and maybe a optional toggle", and "if they have gone 40000km we can say thats once round the world. if they have been 380000 km we can say thats the distance to the moon"):** a map whose home is in the United States shows its distances in miles (kilometres beside them), any other map in kilometres (miles beside them), unless the viewer chooses in Settings ("Distances": automatic, always kilometres, always miles). The statistics and the flight log say what the distance is like, from a list of twenty things: the edge of space, the space station, the Camino de Santiago, Land's End to John o' Groats, London to Rome, London to Moscow, the Danube, across the Moon, New York to Los Angeles, London to New York, the Nile, the Trans-Siberian, straight through the Earth, London to Sydney, the Great Wall, the Pan-American Highway, round the world (and times round it), how far light goes in a second, the Moon, the Moon and back (and times there and back). The guess game says km and miles.
- **Planned trips on the map, and "Plan a trip" (22 Nov 2026, the user's wish, from the ideas list):** a place a planned or under-way trip goes to gets its own dash-dot outline (`--map-planned`, per style), a "Planned trip" line in the map key, and the trip on its ticket; taken from the trips, never a status set by hand, and never on a share link; visited and lived-in places unchanged. A ticket's "Plan a trip" opens the trip form titled for the place and makes it the first stop (docs/API.md "Planned trips on the map").

## Agreed so far

| Idea | Decision (14 Nov 2026) |
| --- | --- |
| Tiers | Three: **Economy** (free), **Business** (£4.99 a month) and **First Class** (£9.99 a month), with yearly prices. |
| What sells it | The features and the style: the map, the passport, private sharing. Never gigabytes. |
| Ads | Travel affiliate cards in photo galleries, on Economy maps and (fewer) for non-paying viewers of Business maps. Paying members never see them; First Class maps show none to anyone. |
| Travel Desk | A button that opens travel offers when someone asks: on every tier, so paying members can earn the site commission too. |
| Photos on Economy | No originals, but a print-quality copy, so printing works on every tier. |
| Videos | First Class only. |
| Always free | Sharing, unlimited viewers, the passport, challenges, slideshows and country pages: they're what make people share. |
| Playlists | Slideshows of the map's own photos: worldwide and per country. Private, like the rest of the map. |
| Landmark book | A passport: a stamp per landmark visited, with its photo. |
| Challenges | All four kinds: site badges, personal goals, friends challenges, monthly photo themes. |
| Cultural and seasonal info | Public country pages that search engines index, with a summary in the app. |
| Printing | An affiliate link to a print company first; ordering through the site later. |
| Promotion | Influencers who promote the site get two years free; their followers get their first two months free with the creator's code (9 Dec 2026; a month from 16 Nov). |
| Installable app | A PWA (15 Nov): installable from the browser, online only at first. No app store, no Next.js. |
| Moments | Life events and notes on a country or landmark, e.g. "Had a baby in Canada" (15 Nov). Free on every tier. |
| Maps you own | (16 Nov) Every plan includes 1 map, and any account can pay for more, with no limit: £3.99 a month (£39 a year) on Economy and Business, £5.99 (£59 a year) on First Class. An extra map gets the owner's plan limits. Maps shared with you are free and never count. **Changing (19 Nov, to build):** every account owns up to 3 maps free, the main one on its plan and the others on Economy's limits; each extra map paid for is one more map on the plan (see "Couples and families"). |
| Photo allowance | (16 Nov) Belongs to the map, not to each uploader. Every map you own gets your plan's full allowance; nothing is split between maps. |
| Editors | (16 Nov) Up to 10 editors on any map, on every tier: the family adds photos to the owner's map with their own logins. Viewers and share-link visitors are unlimited. **Changing (19 Nov, to build):** up to 5 editors, with co-owners counted apart. |
| Co-owners | (19 Nov, to build) A partner or the other parent gets their own login and every power the owner has on that one map except deleting it, handing it over, paying for it and removing a co-owner. One login per person, never shared. |
| Invite offer | (19 Nov, to build) Someone who signs up from an invite to a Business or First Class map gets that plan at half price for their first 3 months, if they subscribe within 7 days. Never on top of a promo code. |
| Children | (16 Nov) Under 13: no account, but they can be travellers on a map. 13 to 17: an account with a parent's or guardian's permission, so teenagers can be editors. The terms say so. |
| Group trips | (16 Nov) A trip can be shared between people's accounts: everyone on it adds photos, and each can add the trip to their own map. Up to 20 people per trip, separate from the map's 10 editors. Their photos use the organiser's map allowance. |
| Transferring a map | (16 Nov) An owner can make someone else the owner (e.g. Mum, when Dad's email is no longer used), and an admin can do it when the owner can't (a death, a lost email). |
| Country notes and moments | (16 Nov) Both: each country keeps one note ("I want to visit here"), and moments are events ("We saw a volcano", "We had our baby in Paris"). |

## The pitch

What makes the site different. It should be said everywhere a visitor is deciding: the home page, About, FAQ, Pricing, sign-up and the country pages' "Start your map" box.

- **Private by default.** Photos are seen only by the people you add or give the link to: Google Docs sharing for a travel album.
- **Not a social network.** No followers, likes or algorithm, so nothing has to be perfect. The blurry, rainy, wrong-turn photos are the memories.
- **Your world, filling in.** Every photo colours your map and stamps your passport.
- **Free, without tracking.** Economy is paid for by travel offers chosen from the country you're looking at. Nothing about you or your photos is sent to advertisers.

Headline ideas: "Real trips, not perfect photos." "Your travels. Your people. Nobody else."

**The Pricing page sells the features and the look, not storage.** People will compare a paid plan with plain photo storage, which costs a couple of pounds a month for far more space. Lead with the map, the passport, private sharing and the style; the photo limits are a line in the table.

## How the site earns

| Source | When | Notes |
| --- | --- | --- |
| Business and First Class | Launch | The steadiest income. |
| Ad cards in galleries | Launch | Affiliate links: paid per booking, not per view. |
| Travel Desk | Launch | The same affiliate links, opened on request. Paying members use it too, so the site can earn twice from them: the membership and the booking. |
| Print affiliate link | After launch | Small commission per order. |
| Ordering prints through the site | Later | You set the price and keep the margin; needs checkout and order handling. |

Affiliate income stays small until the country pages bring visitors, so the memberships carry the site at first.

## Tiers: Economy, Business and First Class

| | Economy | Business | First Class |
| --- | --- | --- | --- |
| Price | Free | £4.99 a month or £49 a year | £9.99 a month or £99 a year |
| Maps you own | 1 included; each extra map £3.99 a month or £39 a year (to build: 3 free) | 1 included; each extra map £3.99 a month or £39 a year (to build: 3 free, 2 of them on Economy's limits) | 1 included; each extra map £5.99 a month or £59 a year (to build: 3 free, 2 of them on Economy's limits) |
| Photos per country, on each map | 30 | 200 | 1,000 |
| Best copy kept of each photo | A 2,400 px print copy | The untouched original | The untouched original |
| Videos | No | No | Yes |
| Ad cards in galleries | Shown to everyone viewing your maps | You never see them; non-paying people viewing your maps see fewer | None, for anyone viewing your maps |
| Editors on each map (people besides the owner who can add photos) | Up to 10 (to build: 5, plus co-owners) | Up to 10 (to build: 5, plus co-owners) | Up to 10 (to build: 5, plus co-owners) |
| Extras | The red and gold Economy passport cover; the map's own design (free on every plan, below) | A navy and silver Business Class passport cover | A black and gold First Class passport cover; a print discount once printing goes through the site |
| Storage safety net, on each map | Not needed | 50 GB | 200 GB |

**Every tier gets:**
- sharing, with unlimited viewers and share links;
- every map other people share with you, free: they never count as maps you own;
- the passport, challenges, slideshows and country pages;
- the Travel Desk;
- "Download all my photos". UK data protection law (GDPR) lets people get a copy of their own data free of charge, so it can't be a paid perk.

**In the code** the plans are `FREE`, `REGULAR` and `PREMIUM`. Their display names, prices and limits live in one constants file, so renaming a tier never touches the database.

### Photos per country

- **What counts:** the photos on that map in that country, whoever added them. The owner and the map's editors share the map's allowance, which follows the owner's plan; an editor's own plan adds nothing to it. So ten editors on a free account's map still share 30 photos of France, and the owner's plan pays for the storage. (This replaces the current rule that usage counts against the uploader.)
- **Each map has the full allowance.** Nothing is split: a Business owner with a family map and a personal map can keep 200 photos of France on each.
- **Hidden photos count;** deleting one frees the space.
- **At the cap,** uploading for that country says "30 of 30 photos of France", with an upgrade button. It bites first in the countries people visit most, often their home country, which is where the upgrade prompt will appear.
- **Where it's checked:** when an upload is presigned and again at confirm-upload, the tier hooks already in SITE-DESIGN.md.
- **A cheap lever.** Raising Economy's cap costs very little: 50 per country is a few pence a month even for a heavy user.

### Which copies each tier keeps

Every tier still keeps three files per photo; Economy's third file is a print copy instead of the original.

| File | Economy | Business and First Class |
| --- | --- | --- |
| Thumbnail, ~400 px (WebP) | Kept | Kept |
| Display copy, ~1,600 px (WebP) | Kept | Kept |
| Print copy, ~2,400 px (JPEG, location removed, ~1 MB) | Kept | Not needed: the original serves |
| Original, untouched (with its location) | Not kept | Kept |

- **The print copy prints well up to about A4.** At 2,400 px that's 6 × 4 in at 400 dpi, 8 × 6 in at 300 dpi and A4 at about 205 dpi: enough for normal prints and photobook pages. The 1,600 px display copy alone would go soft beyond about 7 × 5 in.
- **It's JPEG** because many print shops don't accept WebP.
- **It's made in the browser** with the other two copies, so it has no location data. The original is never uploaded.
- **Originals are for posters, canvases, cropping, re-editing and a true backup.** That's the honest reason to upgrade.
- **Upgrading doesn't bring back originals** of photos uploaded on Economy; their print copies stay. The upload screen says so: "Economy keeps a print-quality copy (good up to A4). Business keeps your full-size originals."
- **Coordinates** are still saved in the database for the owner and editors, as now.

### Ads by tier

What decides it is the plan of the map's owner and of the person looking:

| Who's looking | On an Economy map | On a Business map | On a First Class map |
| --- | --- | --- | --- |
| A Business or First Class member | None | None | None |
| Anyone else (Economy members, people with the link) | A card every 12 photos | A card every 24 photos | None |

Friends viewing a Business member's map aren't paying, so they see some ads, but fewer, so their experience isn't spoiled. The card details are under Ads below.

### Maps

**Changing (19 Nov 2026, to build):** three free maps per account, editors down to 5, and co-owners. The rules below are what's built; "Couples and families" below is what replaces them.

An **account** is one person's login. A **map** is one world map with its countries, trips and photos. One login can own maps and be added to other people's, and the map switcher (the map's name at the top of the map page) flips between them: "Your maps", then "Shared with you" and "Trips shared with you".

**The rules:**
- **The plan belongs to the person who owns the map,** and pays for it: its photo allowance, its storage, its ads.
- **Every plan includes 1 map,** and any account can pay for more. An extra map gets the owner's plan, and costs:

  | Owner's plan | Extra map, monthly | Extra map, yearly |
  | --- | --- | --- |
  | Economy | £3.99 | £39 |
  | Business | £3.99 | £39 |
  | First Class | £5.99 (it keeps videos, so it uses more storage) | £59 |

  The yearly prices are ten months for the price of twelve, like the plans. An extra map is billed on the same schedule as the plan (monthly or yearly); an Economy account chooses either.
- **An Economy account buying a map** keeps Economy's limits on both (30 photos per country each, print copies, ads). It's the cheapest first payment: £3.99 from someone who would otherwise pay nothing, and they meet Business once a country fills up.
- **No limit on how many maps** someone pays for. The existing 20-new-maps-a-day limit stays, against abuse.
- **Every map gets the plan's full limits:** photos per country, storage safety net, 10 editors. Nothing is split between maps.
- **Maps shared with you are free** and unlimited, whatever your plan.
- **Editors:** up to 10 on any map, on every tier. Each has their own login and adds photos to the owner's map, using the map's allowance. Viewers, and visitors with the share link (no login needed), are unlimited.

**Examples:**

| Who | Maps they own | Maps shared with them | Pays a month |
| --- | --- | --- | --- |
| Sam, travels alone | "Sam's travels" (Economy) | None | £0 |
| Sam wants a family map as well, and stays on Economy | Economy: "Sam's travels" plus "The Smiths" as an extra map, both with Economy's limits | None | £3.99 |
| Sam later fills up France and upgrades | Business: both maps get Business limits | None | £4.99 + £3.99 = £8.98 |
| Jo, First Class, with a solo map and a couple's map | First Class: one included, one extra | None | £9.99 + £5.99 = £15.98 |
| Dad, family of five | "The Smiths" (Business); Mum and three teenagers are editors (4 of 10) | None | £4.99 |
| Mum, an editor on Dad's map | Optionally her own "Girls' trips" (Economy) | "The Smiths" | £0 |
| Grandma | None, and no account | Opens the family map's share link | £0 |

### Group trips

A trip can be shared between people's accounts (decided 16 Nov). Example: Tom has had his map for years and goes on a stag do with eleven friends; they all add their photos to the one trip.

- **Who's on it:** the organiser's trip, on the organiser's map. People are added to the trip by email, as editors or viewers, as trips already allow (`TripMember`). Up to **20 people per trip**, on every plan, separate from the map's 10 editors, so family editors and the stag do never compete for places.
- **Where it shows:** "Group trips" in everyone's map switcher (today's "Trips shared with you").
- **On your own map:** each person on the trip can press **Add to my map**. The trip then shows in their own map's trips, and when it's completed its countries are marked visited on their map too (`TRIP` visits). Nothing is copied: the photos stay in the one trip.
- **Photos use the organiser's map allowance** (30 photos of Czechia on a free map), so a busy group trip nudges the organiser to upgrade.
- **Leaving:** taking the trip off your map, or leaving the trip, keeps the countries already marked on your map (visits are never taken back).

### Transferring a map, and leaving

- **Transfer ownership** (decided 16 Nov): the owner makes someone else the owner, usually an editor already on the map ("Make Mum the owner"). The old owner stays on as an editor unless they leave. The map's plan becomes the new owner's.
- **Admin transfer:** when the owner can't do it themselves (a death, a lost email address), an admin moves the map from the admin page after checking off the site, as other services handle bereavement.
- **Changing an account's email** already exists for someone who can sign in.
- **Leaving** (decided 16 Nov; today's code does otherwise until it's built):
  - deleting an account asks about each map it owns: hand it to someone, or delete it (today: maps with editors pass to the longest-standing editor, the rest are deleted);
  - an editor deleting their account is asked whether to leave their photos on the maps they added them to, with "leave them" as the default, since they use the map's allowance (today: they're deleted);
  - a map that becomes someone's extra map through a transfer stays fully usable for 60 days before it needs paying for.

### Children and editors

- **Under 13: no account.** A parent lists them as travellers on the family map (a first name is enough) and adds photos for them.
- **13 to 17: an account with a parent's or guardian's permission,** so teenagers can be editors on the family map. The owner who adds an under-18 as an editor confirms they're the parent or guardian, or have that person's permission.
- **Editors see everything on the map,** including where each photo was taken (the exact location is editor-only), so owners should only add children to maps they're happy for them to see in full.
- **Sign-up** asks people to confirm they're 13 or over, together with the terms (an unticked box, done 16 Nov 2026).
- **The terms and privacy policy** say all of this (`client/src/utils/data/termsData.js`, "Children on a map" and "Children", 16 Nov 2026).
- **The UK Children's Code** (the ICO's Age Appropriate Design Code) applies to a service teenagers use: high privacy by default, no nudging, location off by default, no profiling. The site is already private by default and shows locations only to editors; do the code's self-assessment before launch (LAUNCH-CHECKLIST.md).
- **Later, if asked for:** child logins a parent creates and manages, without an email address.

### Taking your travels with you (built 19 Nov 2026; docs/API.md "Travel copies")

A child who grows up and starts their own solo map can bring their share of the family map with them. Decided by the user on 19 Nov 2026:

- **Copied, not linked:** the photos, trips and moments become theirs for good, so changes to the family map, or its deletion, never take them away. The family map keeps everything too.
- **The owner approves:** the child (signed in, on the family map in any role) asks, saying which of its travellers they are, and the family map's owner (or a co-owner) approves, since the photos are the owner's uploads. A traveller linked to someone else's account can't be chosen.
- **Choosing what comes across:** by trip (the trips they went on, `TripTraveller`), by country, or photo by photo. The moments about them (`MomentTraveller`) and their photos are offered too, as are the countries those trips visited, with their first-visit dates, and the passport stamps from the copied photos.
- **Edited afterwards:** the copies are ordinary photos on their own map, so they remove any they aren't in.
- **Plan limits apply** on their map, as for any upload: an Economy account takes up to 30 photos a country and is offered an upgrade for the rest.
- **It can be done again,** for family trips after they've left home.
- **Real copies of the files:** R2's server-side copy, under new keys on their map, so each photo has its own files and deleting one never touches the other (decided 19 Nov 2026). Storage for the copies costs a few cents a month.
- **Only the child starts it:** a parent can't hand the travels over unasked (decided 19 Nov 2026).
- **As built:** hidden photos and moments stay behind, and so do videos (their files are in Cloudflare Stream, not R2); a copied moment's exact spot is private on the new map until they share it; a country's first visit on the new map comes from the copied photos and completed stops, never the family's own first visit (which may be before the child was born). Where to find it: Settings, "This map", "Bring your travels" (the person asking), and a luggage tag on the family map plus the same section (the owner).

### Upgrades and downgrades

- **Upgrading** takes effect as soon as Stripe confirms payment. Switching between Business and First Class is prorated by Stripe.
- **Downgrades never delete anything** (the existing rule):
  - countries over the new cap can't take new photos;
  - originals already kept stay; new uploads keep a print copy;
  - videos stay viewable, but no new ones can be added;
  - ads follow the new plan.
- **Changing plan keeps extra maps:** they take the new plan's limits and price (an extra map on a Business account that drops to Economy stays, at £3.99 with Economy's limits; one that moves to First Class becomes £5.99).
- **Extra maps that aren't paid for** (cancelled, or a payment fails) are never deleted either. They stay viewable and shareable, but take no new photos until they're paid for again. The owner picks which map stays fully active (their first map until they choose).
- **Adding or removing an extra map** changes the Stripe subscription's quantity, prorated.

### Free rules from launch

The tier rules, including the Economy print copy, start the day the site launches. If Economy launched keeping originals with no cap, adding limits later would mean deleting people's originals or keeping two sets of rules forever.

### Complimentary memberships

- **Granting one:** an admin page gives an account a plan for a set time without payment (1 to 36 months), e.g. First Class for 24 months.
- **When it ends,** the account drops to Economy unless they subscribe. Nothing is deleted (the downgrade rules apply).
- **The first use is influencers:** a few travel creators who promote the site (see Getting the word out). It can also go to testers or as an apology.
- **Cost:** a complimentary First Class account costs at most a few dollars a month in storage, and usually pennies.

### Payments

- **Stripe Checkout plus the Stripe customer portal,** monthly and yearly. A webhook sets the account's plan. NextDummy had Stripe checkout and webhook code to reuse.
- **Extra maps are one line on the same subscription,** with a quantity (the number of extra maps), so the account pays once a month or once a year. An Economy account with an extra map has a subscription that holds only that line. Making or deleting an extra map changes the quantity; Stripe prorates it.
- **Promote the yearly prices.** Stripe takes roughly 20p plus a small percentage per payment (check its current UK rates). That's about 5.5% of a £4.99 monthly payment, but under 2% of a £49 yearly one.
- **VAT:**
  - **UK VAT (decided 29 Nov 2026, the user):** the business is a UK company and won't register for UK VAT until its turnover reaches the £90,000 threshold; once registered, the prices include VAT;
  - selling to people in the EU means EU VAT from the first sale (still open; WAITING-ON-YOU.md).
- **Refunds** (decided 16 Nov 2026, the user's choice): in full within 14 days of the first payment for a plan or extra maps (after a promo code's free month, from the first charge), none after that; cancelling ends the plan at the end of the paid period. Made by hand in Stripe's dashboard. Deleting an account cancels its subscription at once (built the same day). The terms say all of this (`termsData.js`, "14 days to change your mind").

  Check both with an accountant. A merchant-of-record payment provider such as Paddle handles VAT for you, but takes a bigger cut.

### Cost check

Cloudflare R2 charges **$0.015 per GB a month**. The first 10 GB a month are free, and downloads cost nothing (checked 14 Nov 2026; see [R2 pricing](https://developers.cloudflare.com/r2/pricing/)). Per-request charges are tiny at this scale: $4.50 per million writes and $0.36 per million reads, with 1 million and 10 million free each month.

| Case | Storage | Cost a month |
| --- | --- | --- |
| Economy user, 30 photos in each of 20 countries (~1.4 MB a photo including the print copy) | ~840 MB | about 1p |
| Business user at the 50 GB safety net (about 10,000 photos with originals) | 50 GB | ~$0.75 |
| First Class user at the 200 GB safety net | 200 GB | ~$3.00 |
| An extra Economy map, 30 photos in each of 20 countries (it earns £3.99) | ~840 MB | about 1p |
| An extra map at the Business safety net (it earns £3.99) | 50 GB | ~$0.75 |
| An extra map at the First Class safety net (it earns £5.99) | 200 GB | ~$3.00 |

Most people will use far less, so the prices are about value, not cost.

A later saving: R2's Infrequent Access class costs $0.01 per GB a month and suits originals, which are rarely opened. It adds a fee each time a file is read and bills each file for at least 30 days.

## Couples and families: co-owners, free maps and the invite offer

Decided with the user on 19 Nov 2026; not built yet. When it's built, move the rules into SITE-DESIGN.md and docs/API.md, and rewrite "Maps" and the tiers table above.

**One login per person.** An account is one email address and one password, and two people never share one. A shared login would give a partner the other's solo maps, account, billing and password, and every photo would look like one person's. Each adult has their own account. Children under 13 are travellers with no login (see "Children and editors").

### Roles on a map

| | Viewer | Editor | Co-owner | Owner |
| --- | --- | --- | --- | --- |
| Sees the map | ✓ | ✓ | ✓ | ✓ |
| Countries, notes, trips, photos, videos, moments, pins, goals, travellers | – | ✓ | ✓ | ✓ |
| The map's name, kind (solo, couple, family) and UK split | – | – | ✓ | ✓ |
| Sharing: adding and removing editors and viewers, the share link | – | – | ✓ | ✓ |
| Removing a co-owner | – | – | – | ✓ |
| Deleting the map, handing it to someone, paying for it | – | – | – | ✓ |

- **Co-owner is for the people the map is about:** a partner, the other parent. Editor stays for helpers, such as a friend adding photos.
- **Every co-owner is one of the map's travellers,** with their own login. Adding one asks which traveller they are, and links that traveller to their account (today only the owner's own traveller is linked, at sign-up). So a solo map has no co-owners, a couple's map one, and a family map up to one fewer than its travellers (at most 19).
- **Limits:**
  - co-owners don't count towards the editors;
  - editors go down from 10 to **5** per map (members plus pending invites). A map that already has more keeps them, but can't add another until it's under 5;
  - viewers stay unlimited;
  - a trip keeps 20 people of any role.
- **The look stays each person's own.** Map style, landmark pins, the sea and the banner are already chosen per account, so a co-owner never changes the owner's.
- **The map runs on the owner's plan,** whoever is looking. A co-owner's own plan doesn't change it.
- **Leaving:** a co-owner can leave at any time; only the owner removes one. If the owner deletes their account, the map passes to a co-owner first (today: the longest-standing editor), and from then on runs on the new owner's plan.

### Inviting someone

1. The owner or a co-owner adds them by email in the share dialog, or from that traveller's row in Settings. They choose the role, and for a co-owner, which traveller this is.
2. An address with an active, verified account becomes a member at once, and gets a "you've been added" email. Any other address gets an invite email, as now (`ShareInvite`, which now also carries the co-owner role and the traveller).
3. The invite's link opens sign-up with the address filled in and fixed, and the traveller's name as the name.
4. **Signing up from the invite link verifies the address.** Only that inbox received the link, which is what a verification email proves. The same step accepts the invite and links the traveller, so there's no second email.
5. They land on the shared map, with a note that their own map is under "Your maps". Their own map's set-up (`/welcome`) waits until they open it.
6. Signing up later with the same address, without the link, still works as it does now: the invite is accepted once the address is verified.

Being on someone else's map never uses one of your own 3 maps.

**Example:** Jo is on First Class, with a couple's map for Jo and Alex. Jo invites Alex as co-owner and as the traveller "Alex". Alex opens the email, signs up from the link and lands on the First Class couple's map as co-owner. Alex also has their own map, on Economy, which they can upgrade by paying for a plan.

### Maps you own: 3 free, then pay per map

- **Every account can own 3 maps without paying.** The main map runs on the account's plan; the other two run on Economy's limits (30 photos per country, print copies, ads).
- **Each extra map paid for is one more map on the account's plan,** at today's prices: £3.99 a month or £39 a year on Economy and Business, £5.99 or £59 on First Class. Paying for one upgrades an Economy map to the plan, or starts a 4th map.
- **An upgrade takes a map to the account's plan,** never higher. Someone on Economy who wants a First Class couple's map makes it their main map and takes First Class.
- **More maps than the account allows** stay viewable and shareable but take no new photos, as unpaid maps do now. This happens when payment stops, or when a map passes to someone who already has 3. Nothing is deleted. A map handed over still gets 60 days' grace.
- The 20-new-maps-a-day limit stays, against abuse.

### The invite offer

- **Who gets it:** a new account made from an invite to a **Business or First Class map**. It goes by the map's plan (the owner's), whoever sent the invite. An Economy map gives no offer.
- **What it is:** **half price for the first 3 months** on that plan, or a lower paid one, for a subscription started within **7 days** of signing up.
- **Once per account,** and only for accounts made from an invite. Someone who already had an account and is added to a map gets none.
- **Never on top of another offer:** an account gets one introductory offer. A promo code typed at sign-up wins (its free month, or its plan for life), and then there's no invite offer.
- **Yearly plans get it too** (confirmed by the user, 19 Nov 2026): the same saving as 3 half-price months, taken off the first year. That's about £15 off First Class (£84.01 instead of £99) and £7.50 off Business (£41.50 instead of £49). Stripe's "half price for 3 months" coupon halves every bill in those 3 months. A yearly plan has one bill, the whole year, so the plain coupon would take £49.50 off a First Class year: hence a fixed amount off for yearly.
- **Where it shows:**
  - the invite email ("Jo's map is First Class: join within 7 days and get First Class at half price for 3 months");
  - sign-up from the invite;
  - the note on arriving;
  - the account's "Your plan" card, with the date the offer ends.
- **In Stripe:** a 50% coupon lasting 3 months for monthly plans, and a fixed amount off once for yearly ones. It's kept on the profile like the promo free month: the plan offered, when the offer ends, and when it was used.
- **The terms and the Pricing page** need to say so, and someone qualified should read them before payments go live.

## Ads: travel affiliate cards

**Where they go:**
- every 12th or 24th tile in a photo grid (world, country and trip galleries), as set out in Ads by tier, with the rates in the tiers constants file;
- one card at the end of a slideshow, where cards show at all, never mid-show;
- two slots on each public country page. These show to every visitor, because the country pages are public travel pages, not anyone's album.

Not in the passport, account pages, login or sign-up.

**What a card shows.** Our own component in the travel-paperwork look, like a travel-agent's brochure: an image, a line such as "Hotels in Kyoto", the partner's name and an **Ad** label.

**How a card is chosen**, first match wins:
1. a planned trip on this map with future dates: its destination;
2. the country being viewed;
3. the country of the photos around the slot;
4. a general card (travel insurance, eSIMs, luggage).

**How it's built:**
- `AffiliateOffer` rows, managed on an admin page. Card images sit in the public bucket.
- A click goes through `GET /go/:offerId` on the API. That adds one to a daily tally (`OfferClickDaily`: offer, day, where the click came from (gallery, slideshow, country page, Travel Desk), count), then redirects to the partner. It records no person, map, share code or time of day (decided 16 Nov 2026: not in `AppEvent`, which is the admin log).
- Earnings are tracked in each partner's own dashboard.

**Privacy:**
- No third-party scripts, pixels or cookies on our pages. The ads need no consent banner, and share pages keep the "no analytics" rule.
- Set `Referrer-Policy: strict-origin-when-cross-origin` explicitly in `.htaccess`, so a partner sees at most our domain, never a share address.
- Links carry `rel="sponsored noopener"`. UK advertising rules (the ASA's CAP Code) require ads to be obviously ads, hence the label. Add an affiliate disclosure to the Privacy and Terms pages and the FAQ.

**Partners to apply to** (check each one's current terms; some only accept sites that already have content and traffic, so apply once the first country pages are live):
- hotels: Booking.com, Expedia Group;
- tours: GetYourGuide, Viator;
- flights: Skyscanner;
- travel eSIMs and insurance;
- or an aggregator such as Travelpayouts, which bundles many travel brands under one account.

## Travel Desk (offers on request)

A **Travel Desk** button on trip pages, the map's country panel and the country pages. Pressing it opens a panel styled as a travel agent's brochure rack:
- when to go, from the country page's month strip;
- partner offers for that place: hotels, tours, flights, eSIMs, insurance.

**On a planned trip,** the links carry the destination and dates where the partner allows it ("Hotels in Lisbon, 12–18 May"). That's the moment people actually book, so it's useful, not an advert.

**Every tier gets it.** It's the way paying members earn the site commission without seeing ads.

**Keeping it welcome:**
- It opens only when pressed. No pop-ups, and no deal emails unless someone opts in separately (UK rules require consent for marketing emails anyway).
- It's labelled: "Partner offers. We may earn a commission if you book, at no cost to you."
- First Class's promise is worded precisely: "No adverts in your albums or on your shared maps. Travel offers only when you ask for them." "No ads anywhere" would be broken by the Travel Desk.
- It's built like the ad cards: `AffiliateOffer` rows and plain links through `/go/`, with no tracking.

## Videos (First Class)

**Decided 16 Nov 2026: Cloudflare Stream.** Every video must play in every browser, so each one is converted by Cloudflare Stream ($5 per 1,000 minutes stored a month, $1 per 1,000 minutes watched; only First Class uploads videos). The browser uploads straight to Stream (resumable), Stream converts it and makes thumbnails, and playback is a signed HLS link. Built as docs/API.md "Videos" describes, server and app (16 Nov); the plan below was the first version (straight to R2, no conversion) and its compatibility risk is gone.

- **Upload:** straight to Cloudflare Stream through a one-off resumable upload link the API signs, like photos go to R2. The server never handles the file.
- **Limits** (proposed):
  - up to 3 minutes and 500 MB each;
  - MP4 or MOV;
  - 20 videos per country.

  The browser reads the length before uploading. The server can only check the size, so the size cap is the real guard.
- **Size guide:** an iPhone records roughly 60 MB a minute at 1080p, and several times that at 4K.
- **Thumbnail:** the browser grabs a frame onto a canvas, as the poster image.
- **Country:** reading the location out of a video file is harder than from a photo. Version 1 asks the uploader, defaulting to the country of the photos around it.
- **Storage:** videos count towards the storage safety net but not towards the photo cap.
- **Playback:** a signed URL in a `<video>` element; R2 supports the range requests seeking needs.
- **Where they show:**
  - in galleries, as a tile with a play button;
  - in slideshows, playing through, then moving on;
  - never in the passport.
- **Compatibility:** iPhones record HEVC by default, which only some browsers play, so every video is converted by Cloudflare Stream (above) and plays everywhere.
- **Videos are First Class's main draw,** so they ship at launch with the tiers.

## Slideshows (the "playlists")

| Slideshow | Plays | Opened from |
| --- | --- | --- |
| Worldwide | Every photo on the map | A "Play my world" stamp in the map toolbar |
| Country | One country's photos | The country panel |
| Trip | One trip's photos | The trip page (same component, so it comes free) |

- **Order:** by date taken, so it plays as a journey, with a shuffle option.
- **Country changes:** in the worldwide show, a title card (the country's poster) appears when the country changes. A stretch goal is the map zooming to the next country.
- **Controls:**
  - play and pause, next and previous;
  - speed: 3, 5 or 8 seconds a photo;
  - keyboard arrows and space, and swiping on phones;
  - full screen.
- **Captions:** place, landmark, date and the photo's caption.
- **Behind the scenes:** the screen stays awake while playing (the Screen Wake Lock API), and the next two display copies are preloaded.
- **Reduced motion:** no pan or zoom effects, just simple cuts.
- **Moments** (16 Nov 2026): in date order, the map's, country's or trip's dated moments come as cards between the photos (see "Moments").
- **Viewers** can play the slideshows. As everywhere else, they never see hidden photos.
- **Ads:** where cards show, one comes at the end, never mid-show.
- **Music:** none in version 1 because of licensing. People can play their own alongside.

## The passport (landmark book)

**First, more landmarks.** The seed has 177 landmarks, exactly one per country, so most passport pages would hold one stamp. Before launch, grow the list to roughly 5–20 per popular country:
- **Source:** Wikidata. Its data is CC0, so commercial use is fine. It has the UNESCO World Heritage Sites (about 1,200, with coordinates) plus well-known sights that aren't on the UNESCO list.
- **New fields:** `isUnesco` (for badges) and `wikidataId`. Each landmark keeps its own `matchRadiusM`; big national parks need a large one.
- **Matching:** more landmarks means more nearby suggestions, but users already confirm every match.

**When a landmark is stamped:**
- A landmark is stamped when a photo of it is confirmed (`PhotoLandmark.confirmed`). No photo, no stamp: ticking a country by hand stamps nothing.
- The stamp holds the earliest confirmed photo. The owner or an editor can pick another.

**The book:**
- **Cover:** the map's name on a passport cover in the poster style, with the camera logo as the crest. First Class gets extra cover designs.
- **Photo page:** the travellers, with their name, birth country and favourite country (already stored on `Traveller`), laid out like a passport's photo page.
- **Visa pages:** one spread per visited country, in order of first visit:
  - an entry stamp with the country's name and the date of its first photo;
  - a stamp for every landmark visited, holding its photo and date;
  - dotted outlines for that country's landmarks not visited yet, so the book doubles as a checklist.
- **Back page:** totals for countries, continents and landmarks.

**How it looks and works:**
- **Stamps** are drawn in SVG: a few shapes (circle, oval, rectangle, triangle), picked from the landmark's id so the same landmark always looks the same. Each is tilted slightly, inked in theme-token colours, with its text set on a curve.
- **Page turning** is a 3D page turn on desktop and a swipe page by page on phones. With reduced motion, pages fade instead.
- **Access:** the owner, editors and viewers (read only). The route is `/maps/:mapId/passport`, `noindex`.
- **No ads** inside the passport.
- **On the map** (built 16 Nov 2026): stamped landmarks' pins are gold, and show whenever pins do; a stamp's photo can be any photo confirmed as that landmark, wherever it was placed.
- **Later:** print the passport as a real photobook (see Printing).

## Moments (life events and notes on the map)

The map shows more than where you've been: it shows where life happened. "Had a baby in Canada." "Got engaged at the Eiffel Tower." "Lived in Lisbon, 2015–2018." "Best pizza of my life, Naples." A moment is a note pinned to a country, a landmark or a place, usually dated, with the people and photos it's about.

In the code it's called a **moment**, not an event, because "event" already means the app's log (`AppEvent`, `server/src/event/`).

**What a moment has:**
- **Where:**
  - a country;
  - optionally a seeded landmark or a place name, as trip stops have now.
- **When:**
  - a date to the day, the month or only the year ("2019"), as people often don't remember the day;
  - a plain note can have no date.
- **Kind:**
  - it sets the moment's stamp icon and wording;
  - the starter list: born, moved here, wedding, engagement, graduated, new job, met someone, celebration, and **something we saw or did** ("We saw a volcano");
  - it's stored as text checked against a list in the code, not a Prisma enum, so adding a kind needs no migration.
- **Title and text:** a short title and an optional longer story, both plain text, cleaned like captions.
- **Who:** which of the map's travellers it's about (optional).
- **Photos:** optional, chosen from the map's existing photos. Nothing new is uploaded, so moments cost no storage.
- **Trip:** optional, when it happened during a trip.
- **Hidden:** shown to editors only, like hidden photos.

**"Had a baby in Canada":**
- a "born" moment offers to add the baby as a new traveller on the map, with Canada as their birth country (`Traveller.birthCountryCode` exists already);
- a moment in a country that isn't on the map yet offers to mark it Visited or Lived. A birth or a move suggests Lived.

**Where moments show:**
- **The country panel:** the country's moments in date order, with "Add a moment" for editors.
- **Landmarks (built 16 Nov 2026):** the landmark's card in the country panel and its passport stamp show the moments that happened there (title and date; the card lists two, then "and N more", and puts landmarks with moments first).
- **The map:** a small marker beside the country's badge or at the landmark, which a viewer setting turns on and off, like the country names.
- **A timeline panel:**
  - the whole map's moments and trips in date order, filtered by traveller: the family's story;
  - it opens from the toolbar, like the other panels.
- **Share links:** viewers see moments unless they're hidden.
- **Slideshows (built 16 Nov 2026):** a show in date order puts each dated moment in as a card (its stamp, kind, date, title, place and story) before the first photo taken on or after it, on screen at least 6 seconds; undated moments and shuffled shows have none.

**Who can do what:**
- **The rules are the same as for photos:**
  - map editors add, edit and delete moments;
  - a trip-only editor can do the same for moments linked to their trip;
  - viewers only read them.
- **Country notes stay, beside moments** (decided 16 Nov). A note is the country's one free-text box: a plan or a reminder ("I want to visit here", "Cherry blossom is in early April"). A moment is something that happened ("We saw a volcano", "We had our baby in Paris").
  - `CountryVisit.notes` is already in the API but no screen shows it: the country panel gets a "Notes" box at the top, editable by editors, read by viewers.
  - A note belongs to the country's visit row, so it can be written for any status, "want to go" included; clearing the status keeps no note (the row goes).
- **No replies from other people** (dropped 16 Nov 2026, the user's decision): a map isn't a social network, so nobody else writes on it.

**Privacy.** Moments can be very personal: a birth, a home.
- In version 1 a place is a landmark or a name, never coordinates, so a shared map can't show where someone lives.
- **A pin on the exact spot** (built 16 Nov 2026, Phase 3): optional, set from one of the moment's photos that knows where it was taken, from the device's location, or by tapping the map. Whether the people the map is shared with see the exact spot is chosen on each pin, off by default (the user's decision, replacing an earlier idea of rounding it to 1 km for viewers: a photo with the moment would give the spot away anyway). The owner and editors always see it; viewers see the pin only when it's shared, never a rounded one. Anyone who can see it gets a link to it on Google Maps, as our map shows countries, not streets.
- Hidden moments, like hidden photos, never reach viewers or share links.

**Tiers:** free on every tier. A moment is a row of text, and its photos already count toward the photo limits.

## Travel challenges

**Shared rules:**
- Progress is counted from the tables that already exist: visits, photos and landmark matches. Only awards and user-made challenges are stored.
- Badges and goals belong to a map, so a couple or family earns them together. **Per traveller (built 16 Nov 2026, Phase 3):** the travel badges (countries, continents, special places, regions) for each person, counted from the completed trips they were on, each dated by the trip that earned it (its last day, else its first; none for an undated trip). Worked out on each load, never stored or announced; the badges panel shows them behind a "whose badges" switch on maps with two or more travellers.
- Badges with no time limit count every visited country, as the map's stats do. Anything with dates (friends challenges, dated goals) counts only countries backed by a photo, because a hand-ticked country has no date.
- **Every tier gets every challenge.** They give people reasons to add photos and to share, which is free promotion.

### Site badges

A fixed list kept in one file of code:

| Group | Badges |
| --- | --- |
| Countries | 1, 5, 10, 25, 50, 100, all of them (227, or 230 with the UK as its nations) |
| Continents | First country on each; all six inhabited continents; Antarctica |
| Regions | Every country in Scandinavia, Central America, the Balkans… (region lists in code) |
| Landmarks | 1, 10, 50 stamps; 5 and 25 UNESCO sites |
| Photos | 100, 1,000 |
| Themes | 3, 6, 12 monthly themes entered |

- **Antarctica** needs a special case: the map has no shape for it, so the country lookup can't place a photo there.
- **When they're checked:** after each photo upload, visit change and landmark confirmation. A new badge is saved with its date and announced with a short pop-up.
- **The badges page** shows them as luggage stickers on a suitcase, in the travel-paperwork look.

### Personal goals

- **Kinds:**
  - a number of countries, optionally by a date;
  - a list of countries: a bucket list, which can start from the map's "want to go" countries;
  - every country in a region or continent;
  - a number of landmark stamps.
- **Progress** shows as a luggage tag on the map. Finishing a goal earns an award.
- **Access:** the owner and editors create goals; viewers can see them.

### Friends challenges

**Built on 16 Nov 2026** (docs/API.md "Friends challenges"), as below, with these decisions:
- **invites are by link only** for now: the join link (a share-code-style secret) is copied and sent however people like; inviting by email, and the starter removing someone, can come later (a new link stops newcomers);
- the map that counts can be one you **own or edit** (a couple sharing one map can both count it); someone who loses it counts 0 until they pick another;
- the measures are new countries (first photo there in the dates), countries with a photo in the dates, landmarks stamped from photos in the dates, and photos entered in the monthly themes in the dates; "photos in this month's theme" became the last;
- a target makes it a race: whoever's target-th item came first leads;
- up to two years long, 50 people a challenge, 30 challenges a person; only the starter changes it or deletes it, and the starter can't leave;
- pages: `/challenges` (yours, and "Start a challenge"), `/challenges/<id>` (the leaderboard, the link, your map), `/challenges/join/<code>` (anyone; sign in to join). "Challenges" is in the nav for signed-in people.

- **Setting one up:** someone picks:
  - a measure: new countries, countries visited, landmarks stamped, or photos in this month's theme;
  - start and end dates;
  - an optional target ("first to 5").

  They invite people by link or email, using the same invite system as sharing. Inviting people who aren't members yet brings in sign-ups.
- **Joining:** each person who joins picks which of their maps counts. Joining is opt-in, and leaving removes them.
- **The leaderboard** shows display names and counts only: never photos, places or maps.
- **Counting:** photos taken inside the dates count (the EXIF date, or the upload date when there isn't one). A "new country" is one whose first-ever photo falls inside the dates.
- **No cheating checks.** Dates can be edited, but it's a game between friends.
- **Sign-in needed:** a share-link viewer can't join.

### Monthly photo themes

**Built on 16 Nov 2026** (docs/API.md "Photo themes"), as below, with these decisions:
- a theme runs for its calendar month in UTC, and members see it only once it starts (a surprise each month); past ones stay as albums;
- **photos only**, never videos, and **at most 20 photos per map** in one theme: an album, not the whole map;
- photos go in only while the theme runs, and come out at any time; a theme with photos in keeps its month and can't be deleted;
- on the map: the badges and goals panel's "Monthly theme" card (choose photos, open the album, past albums) and a line in the photo viewer ("Enter it in this month's theme");
- the theme badges are 3, 6 and 12 themes entered (not a streak: months don't have to run in a row);
- development has an example year (`prisma/seed/themes.js`: "Doors", "Worst weather", "Street food"…); production's are written on the admin page (`/admin/themes`), which lists the coming year's months with no theme.

- **Setting them:** one theme a month, set in advance on an admin page. Seed a year's worth at launch.
- **Themes that fit the pitch:** "worst weather", "street food", "doors", "lost", "the view from the window", "the bad selfie".
- **Entering:** while a theme runs, users add any of their photos, from any date. The entries form a theme album on the map, visible to whoever can see the map.
- **Rewards:** entries count towards streak badges and can be a friends-challenge measure (counts only; the photos stay private).
- **No public gallery** of entries, in keeping with the privacy pitch.

## Country pages: culture and seasons

**Routes:** `/countries`, an index with the map and a list, and `/countries/<slug>`, e.g. `/countries/japan`. They are pre-rendered at build like the other public pages, indexed, and listed in the sitemap.

**Each page holds:**
- **the country's poster** and a stamp-style headline;
- **an overview:** a short one;
- **when to go:**
  - a 12-month strip marking each month best, good or avoid, with a line per season;
  - the weather in words, e.g. "hot and humid; monsoon June–September";
  - the main festivals and holidays, with their months;
  - how regions differ, for big countries;
- **culture:** greetings, etiquette, tipping, dress, what to eat, and a few phrases;
- **practical facts:** currency, languages, plug types, driving side, time zones, emergency number;
- **landmarks:** from the Landmark table, each with "stamp it in your passport";
- **the Travel Desk button and two ad cards:** hotels and tours there;
- **a "Start your map" box.**

**In the app:**
- the country panel shows "Best time: Mar–May, Sep–Nov" and links to the page;
- a planned trip shows how its month rates, e.g. "June: monsoon season".

**Where the content lives:** as files in the client, one per country (e.g. `client/src/content/countries/jp.json` plus `jp.md`), not in the database. It's fixed content that gets pre-rendered, so files keep it in version control and cost no API calls.

**Sources and licences.** The ads make the site commercial, so the licences must allow commercial use.
- **Practical facts:** from Wikidata (CC0).
- **The words:** written for the site, drafted with AI, then checked and edited by hand. Don't copy Wikipedia or Wikivoyage text: it's CC BY-SA, so copied text would have to carry attribution and be shared under the same licence.
- **No climate tables** (dropped 16 Nov 2026, the user's decision): the guides describe the weather in words, in "When to go".
- **A "last checked" date** goes on each page. Festival dates move from year to year (lunar calendars), so write "usually in March".

**SEO** (the playbook applies):
- **Playbook basics:** titles of 60 characters or fewer, descriptions of 120–156 characters, and all content in the pre-rendered HTML.
- **Publish in batches of about 20,** starting with the most-visited countries. A page that isn't written isn't built: no thin placeholder pages in the sitemap.
- **Every page must be checked by hand.** Google penalises mass-produced pages that add little ("scaled content abuse"). Each page also needs something only this site has: the poster, the month strip, the landmark stamps.
- **Build time:** pre-rendering ~200 more pages with Playwright adds build time, so measure it after the first batch.

**"Where to go in <month>" (built 16 Nov 2026, Phase 3; drafts until the user passes them):** twelve pages, `/where-to-go/<month>`, each with its own hand-written introduction (`client/src/content/months/<month>.json`, checked like a guide) and, from the checked guides, the countries at their best that month (poster, the season's line, its festivals), those also good, and the regions at their best where the rest of their country isn't, each linking to its guide. A month is built only once its file is checked **and** the checked guides give it at least three countries (playbook C1, C10: no thin list pages). No index page: the months link each other, the country index has a "Month by month" row, and each guide links its best months' pages, all only to published months. The sitemap's date is the newest of the month's check and its guides'.

## Printing

**Version 1: affiliate link.** Built on 16 Nov 2026 (docs/API.md "Downloads"), but for picking single photos:
1. A **Print or download** button on a country's panel, a trip's Photos card and Settings, "This map" (the whole map, a folder per country) opens a dialog. Editors only (verified or not: it's a read); never through a share link. Not on a single photo: the photo viewer already downloads its best copy.
2. The dialog downloads the photos as a zip made in the browser from signed URLs, so Vercel does no work:
   - Economy photos come from their print copy (good up to about A4);
   - Business and First Class photos come from the original (always JPEG, PNG or WebP: uploads take no HEIC). The dialog warns that originals still hold the location.
   - Videos aren't included (Stream keeps no original; Stream can make an MP4 download per video, at a cost, if people ask).
   - Chrome and Edge on a computer write the zip to disk as it's made, at any size; other browsers hold it in memory, so it comes in parts of up to 500 MB.
3. It then links to the print partner with the affiliate code. The user uploads and orders there. The partner is a travel offer of kind `PRINTS` in placement `PRINT`, imported like the others: choosing one needs no code. Until then development shows a fictional "Example Prints", and production shows a line saying any photo printer takes the files.

**Later:** picking photos for a print order from a gallery (a selection), rather than a whole country or trip.

**Candidate partners** (check their current affiliate terms): UK photo printers such as Photobox, CEWE and Snapfish.

**Later: ordering through the site.**
- The site sends photos straight to a print company's API, such as Prodigi or Gelato.
- Products: prints, canvases, and the passport as a printed photobook.
- It needs Stripe checkout, an order table, the printer's status webhooks, and a reprint and refund policy.
- First Class gets a printing discount then.

## Installable app (PWA)

**Version 1 built on 16 Nov 2026**, with a hand-written service worker instead of `vite-plugin-pwa` (no new dependency, and it does exactly what's below; CLAUDE.md "Installable app" has the details). Waiting: the real icons (192, 512 and a maskable one) with the brand, and a try on real phones.

The site becomes installable: "Install app" in Chrome and Edge on Android and desktop, Add to Home Screen on iPhone. It opens from its own icon in a window with no browser bar. There's no app store, and it doesn't need Next.js. A PWA is a web manifest, a service worker and HTTPS, which the Vite site can have as it is.

**Already there:**
- `manifest.json`, built from `constants.js` in `vite.config.js`, with `display: standalone`, 192 and 512 px icons and a maskable 512 (the brand's, from `images/src/tools/brand-assets.mjs`);
- the `apple-touch-icon`;
- `worker-src 'self'` in the CSP.

**Version 1: installable, online only.**
- **The service worker:** made at build by `vite-plugin-pwa` (Workbox). It caches the app's own files (`/assets/`, fonts, the app shell), so repeat visits start from the device.
- **Opening a page offline:**
  - signed-in pages (`CLIENT_ONLY_ROUTE_PREFIXES`) fall back to `app-shell.html`, not the plugin's default `index.html`;
  - public pages load their own pre-rendered HTML from the network first.

  Either way, a "You're offline" message shows instead of an empty map.
- **Never cached:**
  - API responses: they're private and tied to the login cookie;
  - signed photo URLs: private photos would stay on the device, and the URLs change every hour anyway;
  - the secret addresses (`/shared`, `/invite`, `/reset-password`, `/verify-email-address`).

  Country posters are public, so they can be cached.
- **Updates:** `sw.js` must be served with `no-cache`. Today `.htaccess` gives every `.js` outside `/assets/` a day, so a broken service worker could stay on devices for a day. Change `.htaccess` and `netlify.toml` together.
- **Registered only on the live site:** in production builds, after the page has loaded. Never in development or mock mode, and never in the pre-render's headless Chromium.
- **Icons:**
  - real 192 and 512 px icons, plus a maskable one that Android crops to its own shape;
  - an `id` in the manifest.

  They wait on the brand assets (phase 0).
- **Logging in on iPhone:** while the API is on another site (Vercel), Safari treats its login cookie as third-party, whether the site is installed or not. Moving the API to `api.<domain>`, already planned, fixes both.

**Offline: the site's own pages, never its data** (decided 16 Nov 2026, the user's decision; built the same day).
- The app needs the internet for everything that's people's own: maps, photos, trips, moments, the account. Offline, those pages say "You're offline". No map is kept on the device, so the old idea of reading the last map offline is dropped.
- What's written into the site is kept: the installed app (opened from its icon) keeps every public page (home, about, FAQ, pricing, contact, legal, the published country guides and month pages) and all the site's code, styles and fonts (about 1 MB a deploy), so those pages open offline even if they were never visited. Images are kept once they've been shown; posters and photos come from other hosts and need a connection.
- In a browser tab nothing more is kept than before (the app shell, the files it loads, and the pages visited), so ordinary visitors don't download the whole site.

## Getting the word out

**The launch and the year after it, with the social media plan: [docs/launch/GO-LIVE.md](launch/GO-LIVE.md)** (7 Dec 2026). What to say about the site: [docs/business/SELLING-POINTS.md](business/SELLING-POINTS.md).

- **Shared maps.** Every shared map shows friends and family what the site does. A small "Make your own map" link on share pages turns viewers into sign-ups. (7 Dec 2026: the slideshow, postcard and game pages and the embed have one; shared maps and trips don't yet: [JOBS.md](JOBS.md) job 3.)
- **Challenges.** Friends challenges and monthly themes give people reasons to invite others and come back.
- **Country pages.** Search traffic, which grows slowly from launch.
- **Influencers.** **Decided (16 Nov):** a creator who promotes the site gets **two years free** (a 24-month complimentary membership, First Class unless decided otherwise per creator). Smaller creators with engaged travel audiences fit the budget best.
  - **Their own link or code.** Each creator gets a sign-up link or code, so you can see who brings sign-ups; the code is stored on the account. **Decided (16 Nov):** anyone who signs up with it gets **their first month free on whichever paid plan they choose**: a 30-day Stripe trial on their first paid Checkout, **with a card**, charged from then on unless they cancel first. The same for every code (docs/API.md, "Promo codes"). **Changed 9 Dec 2026 (the user: "ok 60"):** once everyone could try a plan free for 30 days, a creator's code gives **the first two months free** (60 days, still with a card), in place of the trial; a member's invite code stays a month.
  - **Labelling.** Under UK rules (ASA and CMA influencer guidance), a free membership given in return for promotion makes the post an advert, so it must be clearly labelled, e.g. "Ad" at the start. Put that in the agreement.
  - **Ask for honesty.** A real post or video showing their map and passport, not a script.
  - **The agreement:** [docs/business/CREATOR-AGREEMENT.md](business/CREATOR-AGREEMENT.md) (agreed 16 Nov 2026; a lawyer should read it before the first one goes out): one post or video within 60 days showing their own map, with their code, kept up 12 months, labelled "Ad", with the followers' offer described accurately (card needed, renews after 30 days).

## Database additions (draft)

Reviewed on 15 Nov 2026 in [DATABASE-REVIEW.md](audits/DATABASE-REVIEW.md), which changes parts of this table (plans in their own tables, `PhotoLandmark.mapId`, `Photo.shotAt`, ad clicks counted per day) and lists the decisions it needs.

| Model or field | For |
| --- | --- |
| `User.plan` (`FREE` / `REGULAR` / `PREMIUM`), `planSource` (`STRIPE` / `COMPLIMENTARY`), `planEndsAt` | Tiers, complimentary memberships |
| `Subscription` (Stripe ids, status, renewal date, `extraMaps`: how many extra maps are paid for) | Payments, extra maps |
| `TravelMap.uploadsLocked` (an extra map that isn't paid for: viewable and shareable, no new photos) | Extra maps |
| `User.referralCode` (the influencer code they signed up with) | Promotion tracking |
| `PhotoVariant` size `PRINT` (the Economy print copy) | Tiers, printing |
| `Photo.kind` (`PHOTO` / `VIDEO`) and `durationS`. A video's file is its `ORIGINAL` variant; its poster frames fill `THUMB` and `DISPLAY` | Videos |
| `Landmark.isUnesco`, `Landmark.wikidataId` | Passport, badges |
| `LandmarkCover` (map, landmark, photo) | The photo a passport stamp shows |
| `BadgeAward` (map, badge key, date earned) | Site badges |
| `Goal` (map, kind, target, settings, deadline, date achieved) | Personal goals |
| `FriendChallenge`, `FriendChallengeEntry` (challenge, user, map) | Friends challenges |
| `PhotoTheme` (month, title, blurb), `PhotoThemeEntry` (theme, photo) | Monthly themes |
| `AffiliateOffer` (partner, kind, country, title, image key, URL, weight, active) | Ad cards and the Travel Desk |
| `OfferClickDaily` (offer, day, placement, count) | Counting ad and Travel Desk clicks, with nothing about who clicked |
| A map ownership transfer: no new table (`TravelMap.ownerId` changes, the old owner becomes an editor); logged as an `AppEvent` | Transferring a map |
| `Moment` (map, kind, title, text, `happenedOn` with `datePrecision` `DAY` / `MONTH` / `YEAR`, country, landmark?, place name?, trip?, hidden, created by), indexed `[mapId, happenedOn]` and `[mapId, countryCode, happenedOn]`; `MomentTraveller` (moment, traveller); `MomentPhoto` (moment, photo, position). `CountryVisit.notes` stays (the country note) | Moments |

| `TripMap` (trip, map, added by, added at): a group trip added to someone's own map. The trip shows in that map's trips, and completing it adds `TRIP` visits there too | Group trips |
| (19 Nov, to build) A `CO_OWNER` member role; `ShareInvite` carries the traveller a co-owner will be; `Traveller.userId` set when a co-owner joins; the invite offer on `Profile` (plan, ends at, used at) | Couples and families |

The per-country cap counts the map's existing `Photo` rows in that country (the `[mapId, countryCode, …]` index serves it). The 10-editor cap counts `MapMember` rows with the `EDITOR` role.

## Decisions in SITE-DESIGN.md this changes

When each part is built, update these sections there:
- **Pages:** country pages and a Pricing page join the indexed, pre-rendered pages and the sitemap.
- **Photos:**
  - Economy keeps a 2,400 px JPEG print copy instead of the original;
  - "the original is always kept" becomes Business and First Class only.

  It's still three files per photo.
- **Storage use and future paid tiers:** becomes the three tiers, from launch, and "usage counts against the uploader" becomes "usage counts against the map", on the owner's plan. Owning a second map needs an extra-map payment, on any plan.
- **Sharing:** up to 10 editors on a map; adding an under-18 editor needs the parent's or guardian's say-so (see Children and editors).
- **Privacy rules:**
  - ad cards on Economy maps, and fewer for non-paying viewers of Business maps, as plain links with no ad scripts;
  - the Travel Desk;
  - the referrer policy.
- **Removed from the template:** Stripe comes back.
- **Stack and hosting:** the service worker, and `sw.js` served with `no-cache` (`.htaccess`, `netlify.toml`). What it never caches goes under the privacy rules.
- **Moments:**
  - `docs/API.md`: the moment routes (per map, per country, and through share links);
  - the access rules: as for photos, hidden ones for editors only;
  - the mock handlers;
- **Home, About and FAQ copy:** the pitch above.

## Phases

| Phase | What | Why this order |
| --- | --- | --- |
| 0. Finish the port | SITE-DESIGN.md's open items: run everything for real, the domain, the brand assets | Nothing above works until the base does |
| 1. Launch | <ul><li>the pitch copy and a Pricing page</li><li>the three tiers with Stripe, the print copy and complimentary memberships, extra maps, and the 10-editor cap</li><li>First Class videos</li><li>ad cards and the Travel Desk</li><li>slideshows</li><li>the passport, with the landmark expansion</li><li>site badges and personal goals</li><li>the first ~20 country pages</li><li>influencer outreach</li><li>the installable app (PWA), online only</li><li>moments, with the timeline panel</li></ul> | <ul><li>The tier rules must exist from day one.</li><li>Videos are First Class's main draw.</li><li>Memberships, cards and the Travel Desk are the income.</li><li>The passport and slideshows are the headline features.</li><li>Country pages start the slow SEO clock and help affiliate applications.</li><li>The PWA is a small job once the brand icons exist, and makes the map feel like an app on a phone.</li><li>Moments cost no storage and make the map a family's story, not only a list of countries.</li></ul> |
| 2. After launch | <ul><li>print link and download</li><li>monthly themes</li><li>friends challenges</li><li>more country pages</li></ul> | Each builds on the launch features; friends challenges need people already using the site |
| 3. Later | <ul><li>"Where to go in <month>" pages</li><li>ordering prints and photobooks through the site, with the First Class discount (print companies to be approached once the site is finished)</li><li>per-traveller badges</li><li>video transcoding if needed</li><li>Infrequent Access storage for originals</li><li>moments pinned to a spot on the map</li></ul> | More work, more risk, or waiting on demand |

## Sharing links: one share dialog and link previews (agreed 29 Nov 2026)

The user's wishes, agreed as planned here on 29 Nov 2026:
- every link the site gives you to share goes through one dialog where you pick how to send it, with a ready-made message (**built 29 Nov 2026**, below);
- once pasted into a chat or a post, the link shows its own preview rather than the site's (**built 29 Nov 2026**, below).

### The share dialog (built 29 Nov 2026)

- **One shared piece, not a copy each** (the user: "i dont want to have unneeded code copies"). About nine places each had their own link field, "Copy link" and, in some, a share-sheet button. Now there's one link box, `components/common/ShareLinkBox.jsx`, with the field, "Copy link" and "Share", plus each place's own touches:
  - the map's sharing dialog (with its share code, and "Reset link" asked first);
  - slideshows and postcards (each with "Open it"; `ShowLinkBox` and `PostcardLinkBox` went, as did the map's own `ShareLinkBox`);
  - Vs mode and friends challenges (with "Make a new link");
  - "Invite a friend", guess games (with Delete) and gifts (no field, with "Open the gift").

  The "Welcome home" tag's "Send my map's link" opens the map's sharing dialog, so it has the box too.
- **One share dialog** (the user: "dont i have a component for sharing badges or awards"): "Share" (`components/common/ShareLinkButton.jsx`, also alone on the guess page as "Challenge your friends") opens the dialog that already shared pictures, `ShareCardDialog`:
  - with `link`, the message and the ways to send (`ShareLinkChoices.jsx`);
  - with `card`, the pictures as before: badges, collections, Vs medals, the map's picture and the year in travel. A chat link carries words only, so a picture still goes by the share sheet or Save.

  The picture's drawing loads only for a picture, so a link alone never loads the map's outlines.
- **The message** (`utils/sharing/shareLinks.js`) is ready-made and can be changed in the dialog ("Your message"). The link goes after it. A sender is named by first name, never "him" or "her":
  - a challenge: "Charlie challenges you to Two years on the road. Try and beat Charlie on My Planet View:" (the user's wording);
  - Vs mode: "Charlie wants to compare travels with you on My Planet View. Who's been further?";
  - a map: "Have a look at my travel map on My Planet View:", and a trip "Have a look at our trip, <name>, on My Planet View:";
  - a slideshow, a postcard ("I've sent you a postcard from France. Turn it over…"), a guess game, a score, "Invite a friend" and a gift each have their own.
- **The ways to send** (`utils/sharing/shareTargets.js`), each built from the message and the link, and nothing from those sites loads until one is pressed:
  - WhatsApp (`https://wa.me/?text=`) and Telegram (`https://t.me/share/url?url=&text=`);
  - Messenger (`fb-messenger://share/?link=`) and a text (`sms:?&body=`), both on touch screens only (`(pointer: coarse)`);
  - email (`mailto:?subject=&body=`), from the sender's own email app and account (decided 29 Nov 2026, the user: "they send it from their email account we dont send it for them"), so no template, caps or Resend quota;
  - Facebook (`https://www.facebook.com/sharer/sharer.php?u=`, the link only, as Facebook takes no ready-made words) and X (`https://x.com/intent/post?text=&url=`);
  - "More": the phone's own share sheet (`navigator.share`), where the browser has one; Instagram, Snapchat, Signal and the rest are only reachable this way;
  - "Copy link" and "Copy the message".

  `openAddress` opens a website in a new tab, and an app's address where it is.
- **The look:** a grid of paper buttons, each with the app's icon and name (react-icons; X's mark is the site's own `X_ICON`, as react-icons' `fa6` set is one very large file).
- **Analytics:** the `share` event says how (`method`: `copy`, `sheet`, `whatsapp`, `email`…) and what kind of link (`content_type`: `challenge`, `slideshow`…), plain words only; the privacy policy says so (1.5.1).
- **Ad blockers:** the ways to send are buttons, never links, as the social-sharing lists (Fanboy's Social, AdGuard Social) hide links by their address. Their names avoid `share-buttons` and `social-share`, and the new files pass `check-blocker-names`.
- **Tests:**
  - client unit tests: every target's address with the words encoded, the touch-only ones, the messages, the box, the dialog, and each place it replaced;
  - e2e in mock mode (`tests/e2e-app/shareLinks.spec.js`): a challenge's link by WhatsApp and X, the message changed and copied, and the map's link opening the dialog over the sharing dialog. `window.open` is caught, so nothing leaves the test.

  No server change.

### Link previews (built 29 Nov 2026; docs/API.md "Link previews")

- **Why:** a chat app or social site that's sent a link fetches the page and reads its `og:` and `twitter:` tags; it never runs the page's code. Our share pages are client-only, so every one showed the app shell's tags: the site's title and `brand/og-default.jpg`.
- **Which links:** a map's or trip's share link (only while its link is on), a challenge's and Vs mode's join links, a slideshow, a postcard and a guess game. Never invites, gifts, unsubscribe or reset links, whose tokens stay out of previews.
- **What each shows:** only what its page shows someone signed out:
  - a map: its name and counts, its places coloured on the world;
  - a trip: its title, days and countries, those coloured;
  - a challenge: "Charlie challenges you: <title>", its days and how many are in;
  - Vs mode: "Charlie wants to compare travels: <title>" and how many of 8 are in;
  - a slideshow: its title and how many photos play, never a photo;
  - a postcard: "A postcard from France", who it's from, the place coloured (not the card's front: the sender's own photo is private, and drawing the front on the server would be a second copy of the client's drawing);
  - a guess game: its title, rounds and its map's name.

  A code that opens nothing, or a map whose link is off, gets the site's own preview.
- **The API** (`routes/previews.js`): `GET /api/previews/page?path=` answers the app shell with the link's head, and `GET /api/previews/image/:kind/:id.png?v=&t=` the picture, signed so ids can't be probed. A code that opens nothing counts against a lookup limit per IP; a real link never does, as every WhatsApp preview comes from a few Meta addresses.
- **The pictures:** 1200 × 630 PNGs in the share card's look and colours, drawn on the server as an SVG (the world map from `countryShapes.json` and the UK's nations) and made a PNG by resvg, with the site's own fonts (Poppins made into TTFs from the client's own files, and the travel font). **Changed from the plan:** nothing is stored in the bucket; Vercel's CDN keeps each picture a day by its address, which changes with what it shows. Simpler, and no clean-up job.
- **Sending bots there, never people:** the bots' User-Agent words and the pages are one list in the client (`utils/seo/linkPreviewBots.js`).
  - **Netlify (the live test):** an edge function, `netlify/edge-functions/link-preview.js`.
  - **Apache (InMotion):** the build writes a rule into `.htaccess` and `link-preview.php`, a small PHP file that asks the API. **Changed from the plan:** always PHP rather than asking InMotion about `mod_proxy`, as shared hosting usually refuses it and PHP is always there. Never a redirect, as Facebook and X take a redirect's last address as the link's own.

  Everyone else gets the site as today.
- **Check by hand once live:** Facebook's Sharing Debugger, and a link sent in WhatsApp and iMessage (the launch checklist's "Link previews").
- **Tests:**
  - server unit tests: the addresses, each kind's words, the head, the signing, the picture drawn as a PNG;
  - integration tests: each kind's page and picture, a map's link off and on, a signed address changed, unknown codes, and the limit;
  - client unit tests: the bots and pages, the Apache rule's patterns, and the edge function.

## Ideas not built yet

The open ones are also on the one list of everything still to do, [todo.md](todo.md); this section keeps their background.

The lists from "what else can we do to compete" (21 and 22 Nov 2026) and the user's own additions. Built from it: on 21 Nov 2026 the selling-point wording, richer travel stats, family extras, and give a month, get a month; on 22 Nov 2026 the map as a printed poster (its file), "Where to go next", the countdown to the next trip, comparing maps, ticking your countries when a new map first loads, and planned trips on the map; on 23 Nov 2026 strings between countries (see "Build status").

**Quick**
- **Supporter badge:** a small mark on paid members' shared maps, so every shared map advertises the paid plans. **Built 24 Nov 2026** (Build status, "The supporter badge"): on the banner, on by default, turned off in Settings.
- **The supporter badge as a Blender picture, if the live site turns out slow** (24 Nov 2026, the user's note): the badge is drawn in CSS with plain foil-coloured lettering (the passport's shiny `foil-text` held Settings' first paint back about five seconds in the phone tests, so it was dropped). If the live site is slow on real phones, swap the drawn tag for a small toon-shaded enamel pin rendered like the landmark models (`images/src/models/toon.py`: a gold compass star for First Class, silver for Business; two WebP sizes, a few KB each), keeping "First Class member" as real text beside it, so it stays sharp and translatable. Also worth checking then: the passport cover uses `foil-text` throughout.
- **Waiting list and founder pre-sales** ("Get early access"): shows whether people will pay before spending on launch. **The founder offer was built 9 Dec 2026** as the founding members' price ([JOBS.md](JOBS.md) job 14: Business and First Class cheaper for the first 500 paying members, for as long as they pay). **No waiting list** (the user, 10 Dec 2026: not needed).
- **A visited-country animation** (21 Nov 2026, the user's wish; the same idea as the scratch-off reveal, so built as one): marking a country visited or lived in (the ticket, the country list, a "been here" tick) should feel like a moment: the country fills in with its colour (or is scratched off, as the Scratch Map does) and its star sticker is pressed on like a stamp. Made for short videos. A plain change with reduced motion. **Widened 23 Nov 2026 (the user's wish):** a celebration screen with stars and the little 3D model when a landmark is ticked "been here", saying it's stamped in the passport (decided 23 Nov 2026: a tick stamps the passport, built that evening); more models are being made, and a landmark with none yet shows its photo. No model in the passport itself. The same for a country marked visited, with its model and poster; one summary screen after "Where have you been?" rather than one per country. **The celebration screen is built (24 Nov 2026; Build status):** landmarks (ticks and confirmed photos) and countries marked from their ticket. Still to do: the fill-in or scratch-off on the map itself, and the summary after "Where have you been?". **As a video to share, the map reveal: [JOBS.md](JOBS.md) job 8a** (7 Dec 2026, the user: "finish the tiktok and ig thing"). **Built 10 Dec 2026 as a video:** the statistics panel's "Make a video", "Map reveal": the map filling in, in the order first visited, each star pressed on, the count climbing and the strings drawing (job 8). The fill-in on the map itself is still to do.
- **Your map as a phone or desktop wallpaper:** the poster drawn phone-shaped or screen-shaped, free; seen every day, and shared. **Built 10 Dec 2026** ([JOBS.md](JOBS.md) job 7): the poster's "Size" list ends with "Phone wallpaper" (1,290 × 2,796 pixels, its words between the lock screen's clock and its buttons) and "Computer wallpaper" (3,840 × 2,160).
- **Seasonal pushes:** Valentine's Day (a couple's poster, a gift year) and Mother's and Father's Day (a family's poster); marketing on what's built.
- **One share dialog for every link** (29 Nov 2026, the user's idea; it began as sending a challenge by WhatsApp or text instead of email invites): a "Share" button opens a dialog where you pick how: chat apps (WhatsApp `https://wa.me/?text=…`, Telegram `https://t.me/share/url?url=…&text=…`, Messenger on phones), a text (`sms:?&body=…`), email, social sites (Facebook's sharer, X's post intent), "More…" (the phone's share sheet, which is how Instagram, Snapchat and Signal are reached, as they have no share link), and Copy. A ready-made message the sender can change first: "Tom challenges you to Most new countries this year. Try and beat Tom on My Planet View: <link>"; the name, never "him" or "her", since we don't know anyone's pronouns. Email as a `mailto:` link, so it goes from the sender's own email app and address (no template, caps or Resend quota; friends trust their friend's address more than ours), unless we decide to send it ourselves as map shares do. Used by the challenge invite (copy only today), Vs mode's invite (a fixed line on the share sheet today) and every other link the site has you share: slideshows, postcards, the map's share link, guess games, "Invite a friend", the trip's "Send my map's link". Pictures (share cards) stay on the share sheet or a download, as chat links carry text only. Until "Share links that preview the map itself" is built, Facebook and the chat apps show the site's own preview, not the challenge's. **Agreed 29 Nov 2026:** planned in "Sharing links: one share dialog and link previews" above.
- **Share links that expire or need a word** (23 Nov 2026, from a look at the competition and thinking wider): a map's or trip's link that stops working on a date, or asks for a word first; Polarsteps' summer 2026 release made privacy a selling point.
- **Story-shaped cards** (23 Nov 2026, from a look at the competition and thinking wider): the share card at 1080 × 1920 for Instagram and TikTok stories, with room for the link sticker, beside today's 4:5 one. **Built 10 Dec 2026** ([JOBS.md](JOBS.md) job 7; 7 Dec 2026, the user: "finish the tiktok and ig thing"): every share picture as a post or a story, its words clear of the top and bottom 250 px, and the year in travel as a story per slide.
- **Your life in travel by age** (23 Nov 2026, from a look at the competition and thinking wider): a chart of countries by the age you first went ("20 countries by 30"), from first visits and a traveller's birth date, side by side for a couple; as a share card too.
- **A calendar feed** (23 Nov 2026, from a look at the competition and thinking wider): planned trips in Google or Apple Calendar through a private ICS link, so the countdown lives where people look.
- **Collector's counts** (23 Nov 2026, from a look at the competition and thinking wider): for serious travellers, the count against other lists too: the UN's 193, the Travelers' Century Club's 330 places, NomadMania's regions (check what each list allows us to use). **The UN's 193 built 24 Nov 2026** (Build status, "Collector's counts"); the TCC's and NomadMania's wait on permission.
- **A country's photos grouped by trip** (23 Nov 2026, the user's question about going somewhere twice): the country's gallery in sections per trip, by date ("Spain at Easter 2010", "Spain 2019", "Other photos"), and "3 trips to Spain" on the ticket.
- **The hidden landmark models when zoomed in** (25 Nov 2026, from the user's question "why are 211 hidden?"): the models kept off a country map (`onMap: false`, as their picture overlaps a more famous one's in the opening view) drawn once the map is zoomed in far enough that they no longer overlap, as small places' names appear by zoom. Check the overlaps again after the HQ remake: its pictures are shaped differently.
- **Choose the passport's cover colour** (25 Nov 2026, the user's wish): today the cover follows the owner's plan. Suggested: every plan picks the leather (burgundy, navy, green, black, blue, as real passports are), while the foil, frame and gilt edges stay with the plan, so the cover still advertises First Class. Per map, or per traveller on a family's map; the printed passport uses it. **Decided 26 Nov 2026 (the user):** only the cover's colour is chosen; the gold or silver lettering stays tied to the plan. **Built 26 Nov 2026** (docs/API.md "Passport"): per map, by the owner or a co-owner, from six leathers (burgundy, navy, black, green, blue, tan) or the plan's own, under the book; everyone who opens the passport sees it. Per traveller isn't built.
- **Share a new badge** (25 Nov 2026, the user's wish): a "Share" button on each award in the pop-up (and in the badge suitcase), opening the share card dialog with a badge card (the badge large, its name and date, the map's counts, the link), as the country collections' medals already do; a preview of the picture and of the words sent with it; goals reached too. **Built 25 Nov 2026** from the pop-up ("Share a picture"; docs/SITE-DESIGN.md "A badge or a goal, shared"), with the post's preview on every share card. **From any earned badge, built 9 Dec 2026** (the user's wish): the badge's own card (`BadgeStoryDialog`, built 27 Nov), which every earned sticker and medal opens, has "Share a picture" beside "Carry on" (the map's owner and editors; never a share link or one traveller's badges), so the suitcase needs no button of its own.
- **The passport's travellers page: photos and more details** (25 Nov 2026, the user's wish): today each traveller is their initials, name, birth country and favourite country. Ideas: a linked traveller's account avatar, else a photo picked from the map's photos and cropped to the box; date of birth for editors only, "Travelling since", home, countries so far, a date of issue and a decorative passport number, a signature (the name in a handwriting font, or drawn with a finger). The user's decision (25 Nov 2026): children's photos show like anyone's, share links too: maps are only ever shared with permission. **Built 25 Nov 2026** (docs/API.md "Passport"): the photo (one of the map's, cropped; else the account's picture), date of birth for editors, home, "Travelling since", date of issue, a made-up passport number and a drawn signature (else the name in handwriting). Not done: a count of countries per traveller (it would differ from each one's own passport without far heavier queries); a photo uploaded just for the passport (it's chosen from the map's photos).
- **The FAQ page: pictures, groups and a closing call to action** (3 Dec 2026, the user's wish: map pictures in a row under the hero, sign-up and plans at the bottom; the rest Claude's suggestions):
  - a row of 3 or 4 captioned pictures under the hero, each one tied to a question: the world map with its stickers ("Private until you share it"), a country's ticket with photos ("Your photos, country by country"), a passport spread ("A stamp for every landmark"), and a country map with its 3D models. Only Regular, Detailed and Christmas are real screenshots in `map-styles/`; the other style pictures are sea artwork. So: new screenshots from mock mode, made as `regular-949` was, with fixed sizes so nothing jumps;
  - the questions in groups under small headings (Privacy and sharing, Photos, Couples and families, Plans and money, Your account), with a row of jump links under the pictures. One column, or one per group, as the two-column grid leaves gaps where one question runs to two lines;
  - at the end: `CallToAction` ("Start your map, free" and "Compare the plans", which needs a second link), then "Still have a question? Contact us";
  - links inside the answers (the Pricing page, the account page, the Polarsteps import), kept out of the FAQ markup's text;
  - new questions: what happens if I stop paying (maps lock, nothing deleted), can I download everything (Print or download, Your data), is there an app (install it from the browser), can I give it as a gift.

  **Built 3 Dec 2026** (the user: "do it all now"; CLAUDE.md "The FAQ page"): three 2:1 pictures, each one link with a one-line title (Europe on the world map, the whole passport open at France, the United States on its own map), tight crops of mock mode with the menus put away (the first try, whole screens shrunk, the user found "so bad"); five groups (Your map, Privacy and sharing, Photos, Plans and prices, Your account) with filled topic buttons; links under five answers; the four new questions; the call to action, set well apart from the questions, with "Compare the plans" and a line to the contact page.
- **Ivory cards on the atlas pages** (3 Dec 2026, Claude's suggestion when the user found the atlas look too blue; 4 Dec 2026, the user: likes it, may come back to it later): the cards (the boarding pass, `PaperCard`, `PageTitleCard`) as clean ivory paper with navy lettering, a deeper gold for edges and small print, and the burgundy button, on the navy leather, so a card looks like a postcard on a dark desk. Mocked up on the contact page: the user's `Design Files/MyPlanetView/My Planet View contact colours` folder, with the CSS that drew it (`1-ivory-cards.css`). A big job: every card, dialog and form on the atlas pages changes, and their contrast needs checking again. Turned down the same day: the navy cards on chestnut leather (the user: "hate chestnut") or bottle-green leather. The user's own direction instead: keep the blue page and change the bar's and footer's colours.
- **A link-in-bio address** (7 Dec 2026, Claude's suggestion while talking over the goal of 1,000 paying members): `myplanetview.com/@name`, a short public address for a map that's shared by link, made for Instagram and TikTok bios: the map, its counts and "Make your own map". People already put their country count in their bios, and apps such as Globe exist only to make that link. Builds on the share link (`/shared/:code`), with a chosen name in place of the code. **The plan: [JOBS.md](JOBS.md) job 9.**
- **A free month for every new account** (7 Dec 2026, the same talk; **built** the same day as free trials with a card, [JOBS.md](JOBS.md) jobs 1 and 12, docs/API.md "Free trials"): today only sign-ups with a promo code get the 30-day trial with a card. Offer it to everyone at the first upgrade prompt: RevenueCat's 2026 figures put trials of 17 to 32 days at about 42% trial-to-paid, against about 2% of freemium sign-ups paying without one. To decide: what a creator's code then gives on top (two months?). **Decided 7 Dec 2026 (the user):** a free member sees "Try Business" and "Try First Class", a Business member only "Try First Class" (a Business member on a First Class trial keeps paying Business). **Built 7 Dec 2026** (the user: "ok keep 30, do jobs 1 and 2"; docs/API.md "Free trials"; CLAUDE.md "Free trials"): 30 days with no card, each plan once per account. Still open: whether to take a card after all, and what a creator's code gives (WAITING-ON-YOU.md).
- **An upgrade dialog at every limit** (7 Dec 2026, the user's wish: "a modal that appears telling them to upgrade when they hit their account limit"): today each limit is a line of text with a link ("Upgrade your plan" or "See the plans", `components/plans/PlanUpgradeLink.jsx`): the uploader at a country's photo cap, saved slideshows full, postcards' Landmarks and Your photo tabs, a video on a plan without them; only a new map past the free ones has a dialog (`ExtraMapDialog`). Instead, one dialog used at every limit: what was hit ("France has 30 of 30 photos"), what Business and First Class give for it, their prices, and a button straight to Checkout (with the free month, if every account gets one). A GA event naming the limit (never a place or id), so it shows which limits sell. **Built 7 Dec 2026** (docs/API.md "Map limits"; CLAUDE.md "The upgrade dialog"): `PlanUpgradeLink` went; "No ads with Business" under an ad card was added on 9 Dec 2026, at the user's yes (the gallery's ad tiles and the slideshow's end card; `NoAdsLink`).
- **Prices in the visitor's own money** (7 Dec 2026; the user: "worldwide always"): the site charges and shows pounds only. Stripe's Adaptive Pricing shows Checkout in the customer's currency and covers new subscriptions (a Dashboard setting; the customer pays about 2 to 4% for the conversion; Stripe's test over 1.5M subscription checkouts reported 17.7% more lifetime value per subscription). Check it works with the free month's trial and the invite offer's coupon. Then the Pricing page in the visitor's currency too, as an estimate from the same rates. **Decided 7 Dec 2026 (the user):** our own round prices in each currency instead (Stripe's `currency_options` on each price, not Adaptive Pricing), chosen by where the visitor is, with a currency picker on the Pricing page. **The plan: [JOBS.md](JOBS.md) job 5.**
- **A founding member's price** (7 Dec 2026, Claude's suggestion when the user asked how to get more people paying; **built** 9 Dec 2026, docs/API.md "Founding members' price"; **agreed** the same day, the user: "i agree with the founding price plan. can the system automatically count the first 500 people?": yes, [JOBS.md](JOBS.md) job 14; the prices agreed the same day: Business £3.99 a month or £39 a year, First Class £7.99 or £79, no end date but the 500, one year after launch if the terms need one): for a set time after launch (say the first 3 months, or the first 500 members), a lower price that stays for as long as the member keeps paying. It gives people a reason to pay now rather than one day. In Stripe it's a price of its own (or a coupon that lasts for ever) used only by Checkouts in the window; a member who cancels loses it.
- **The yearly price first** (7 Dec 2026, the same talk): the Pricing page shows the monthly price big and the yearly one under it, and the account page's choice starts on monthly (`AccountPlanSection`, `ExtraMapDialog`). Show the yearly price as a month ("£4.08 a month, paid yearly") with "two months free", and start the choice on yearly. Yearly members leave less often, which matters for keeping 1,000.
- **Say what Economy does with originals** (7 Dec 2026, the same talk): Economy keeps a 2,400 px print copy, not the photo as taken, and most people won't know until told. A short line where they upload and on the Pricing page: "Business keeps your original photos, as you took them". The uploader's and "Print or download"'s quiet note ("Keep your originals", "Business keeps your originals", opening the upgrade dialog) was built with it on 7 Dec 2026; the Pricing page's line is still to do.
- **Count who reaches a limit** (7 Dec 2026, the same talk, on whether to lower Economy's 30 photos a country): the admin overview counts the free accounts that have hit a plan limit (a country's photos, saved slideshows, a locked postcard tab) in the last 30 days, and how many of them then paid. If few reach 30, a lower number won't sell more plans either. Fits with [JOBS.md](JOBS.md) job 3's funnel.
- **Emails that keep people** (7 Dec 2026, Claude's suggestion when the user asked what else could help reach 1,000 paying members; the user: "we need a doc with email plan to get people to stay"): the plan is [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md), built as [JOBS.md](JOBS.md) job 13.
- **Pause instead of cancel, and ask why** (the same talk; the user agreed members must be kept, and **agreed** this, 7 Dec 2026: "yes offer pause instead of cancel"): people travel in bursts. Before the cancel goes through, offer a pause of 1 to 3 months (Stripe can pause payments) or a move to yearly, and ask one question: why. A trial cancelled gets one offer to stay. In [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md) section 4, built as [JOBS.md](JOBS.md) job 13.
- **What members say, on the Pricing page** (the same talk; **agreed**, the user: "yes great idea about quotes and reviews on the pricing page"; [JOBS.md](JOBS.md) job 15; **built** 9 Dec 2026, docs/API.md "Community counts": the count shows, the quotes and reviews wait on real ones): quotes from the beta group and the first members (GO-LIVE.md section 10), and on the home page a running count of the countries coloured in on the site. Proof where people decide to pay.
- **Reviews collected on the site, for stars in search** (9 Dec 2026, Claude's suggestion when the user asked why the quotes have no review markup): members rate the site from their account page, and every review is shown, none picked out. Only then could review markup earn stars in Google (on the plans as a product, not the business: Google gives no stars to a business's reviews of itself on its own site, nor to reviews copied from Trustpilot). Check Google's review snippet rules at the time.
- **A travel goals card, and a countdown card** (the same talk): "My travel goals for 2027" from the wish list and planned trips, for January's posts, and "23 days until Japan" from the trip countdown; both in the story shape too (the share card's `format: 'story'`, built 10 Dec 2026).
- **A more fun "This map can't be opened" screen** (9 Dec 2026, the user's wish: "need ideas for making this page look a bit more fun"; tried on the dev server's copies, a page for each reason it shows: `/dev/map-error/session`, `/dev/map-error/not-found` and `/dev/map-error/offline`, each drawing the map page's own screen, `MapCantOpen`). The map page now shows a look for each reason (9 Dec 2026: the expired boarding pass, which the user called perfect; the departures board, liked, its circling plane taken out; and a lost luggage tag for a map not found, in place of a postcard the user didn't like). Ideas, the rest not built:
  - Say what happened, in travel words, with the right button: today it shows the server's own line ("No valid session found."). A session that has ended (9 Dec 2026, checked: a signed-out visitor never sees this screen, as the sign-in guard sends them to log in; it shows when the session ended while the tab stayed open, e.g. the database reseeded, signed out in another tab, or 7 days unused, because the page reads the session once and a 401 from the map doesn't sign it out): better to sign the page out on any 401 and go to log in, coming back after; else "Your boarding pass has expired" and "Sign in again" (its "Go to your own map" would only fail the same way); a map not shared or deleted: "This map isn't on your itinerary"; offline or the server down: "Flight delayed" and "Try again".
  - A red rubber stamp slammed across the card at a tilt, "ENTRY REFUSED" or "RETURN TO SENDER", with the celebration's `stamp-slam` (motion-safe only).
  - The card as the login page's boarding pass, flight "MPV 404", its status flipping on a split-flap board from "ON TIME" to "CANCELLED".
  - A lost-luggage tag (`LuggageTag`), swinging gently: "Lost property: one travel map".
  - A postcard's back with a postmark, "Return to sender: address unknown", the reason in the handwriting face.
  - The loading screen's stamps behind it, still and faded, on the dark leather the other atlas pages have (it's plain navy now), so it looks like the screen it replaces.
  - A plane from the loading bar circling the card in a holding pattern, or a compass needle spinning, lost.
  - Something to do instead of a dead end: a random country's poster with "While you're here: where next?"

**Medium**
- **A capital cities checklist** (10 Dec 2026, the user's better idea, in place of a checklist of all cities): every country's capital to tick, free on every plan (Visited sells cities as a paid add-on). The guides don't list capitals yet, so they'd come from Wikidata (its "capital" statement, P36), checked as the guides' facts are. **Built 10 Dec 2026** ([JOBS.md](JOBS.md) job 19's done note; docs/API.md "Capital cities"): a line on each country's ticket, the checklist from the statistics and the country list with suggestions from the map's photos, "12 of 193" in the collector's counts, and four badges. Not in the passport and no pins yet; Israel's, Palestine's and Western Sahara's capitals wait on the guides' wording.
- **Import from Google Maps Timeline:** the Timeline export people can save from Google Maps on their phone (Google moved Timeline onto phones in 2024), read in the browser like the Polarsteps import: every country they've been to, with first-visit dates, in one go. A cheaper first step towards the photo scan. Check the file's format with a real export first.
- **Switch from other map apps:** bring a country list from Visited, Been or a pasted list of country names.
- **People on the map:** pins for where family and friends live ("Gran in Dublin"), so the map of a life includes its people.
- **Decided 29 Nov 2026 (the user): one passport per map, never combined.** "You get a new passport for every map, and all the people are in the same passport": someone with a solo, a couple's and a family map has three passports, as now, so the four ideas below are dropped. What the user wants instead is **the travellers' pages, a page per person, as many as needed:**
  - a couple's map has each person on a page of their own;
  - a family's map has the parents on the first pages, then the children on as many pages as it takes.

  Today the book has one "Travellers" leaf with everyone on it, two by two on a wide screen (`bookLeaves` in `utils/passport/passportBook.js`, `PassportPhotoPage`), so a family of six crowds one leaf. To build: a leaf per traveller (two to a spread on wide screens), parents first. Suggested order: the owner and co-owners (each adult has their own login), then the rest oldest first by date of birth, then those without one. **Decided 29 Nov 2026 (the user): "Whose passport" goes** (one traveller's own pages on a family's map, 21 Nov 2026): "you dont get individual passports for everyone in the family map, they all share one". To build with the pages: take out the passport page's switch (`BadgeOwnerSwitch` with `label`) and the passport routes' `?traveller=` (`travellerFacts`, `map.traveller`, the mock's `dev/mock/passport.js`), and their tests. **Built 29 Nov 2026**, with the pages: a page per traveller, two a spread on a wide screen, the owner and co-owners first, then the rest oldest first by date of birth (`passportTravellerOrder`).
- **Passports across several maps** (27 Nov 2026, the user's question: someone with a solo, a couple's and a family map; dropped 29 Nov 2026, above). Today each map has its own passport, built from that map alone, so they'd have three books, a country visited on two maps having a page in each; on a family's map "Whose passport" gives one traveller's pages from that map; the cover is that map's plan (Economy on a free extra map). Ideas, to choose from:
  - **"My passport", one book for the person:** every map they're a traveller on (their own, and their linked traveller on a couple's or family map someone else owns), counting only their own facts there (as a traveller's passport does now: their trips, the photos on them, moments about them, their ticks). A page per country dated by its earliest visit on any map; each landmark stamped once, the earliest, with which map it came from under it. The cover is the account's plan, with their own colour and lettering. Reached from the account page and from every map's passport.
  - **A passport wallet:** the person's books side by side, solo, couple's and family's, as a family keeps its passports in one holder; press one to open it. Cheap, as each book already exists.
  - **A switch between your maps' passports** on the passport page (the map list beside "Whose passport"): the quickest step, no new counting.
  - **A child's first passport:** a child's pages live on the family's map until they have an account of their own; once they're linked, "My passport" picks up the family map's pages for them, so their book starts at birth.
- **More little 3D landmark models, and on the world map** (22 Nov 2026, the user's wish): Big Ben, the Eiffel Tower, the Colosseum and the Statue of Liberty, the Taj Mahal, the Pyramids of Giza, the Sydney Opera House, Christ the Redeemer, the Great Wall, Mount Fuji, the Parthenon, the Sagrada Família, Saint Basil's Cathedral, Chichén Itzá, Machu Picchu, Angkor Wat, Petra, Neuschwanstein, Easter Island's moai, Kinderdijk's windmills, Hagia Sophia, the CN Tower, Burj Khalifa, Marina Bay Sands, Table Mountain, Borobudur, the Petronas Towers, the Tower of Belém, Ayutthaya, Mount Kilimanjaro, Victoria Falls, Ha Long Bay, Bagan, Prague Castle, the Cliffs of Moher, the Perito Moreno Glacier, Gyeongbokgung, Old Havana and Bryggen are on the country maps, and a hundred more since 23 Nov 2026, then a first for each of the 90 country maps that had none (mostly small islands and territories): 229, a model on every country map (see "Build status"). Since 24 Nov 2026 also 156 more for countries that have one, so a map shows several (`images/src/models/NEXT-MODELS.md`, the user's wish; the 10 whose landmark wasn't in the data once it was added; 20 of them kept off the map where a more famous one's picture would overlap, the user's decision): 385 in all; then 200 more the same day (`NEXT-MODELS.md` parts 3 and 4, buildings, statues and structures, 62 of them kept off the map): 585; then 200 more again (part 5, the same kind, 99 of them kept off the map): 785; then 100 built World Heritage Sites with no model yet (part 6, 27 kept off the map): 885. Still to do: the world map once zoomed in really far (the user's wish: not before), and perhaps the landmark cards and passport stamps.
- **A Schengen and visa days counter** (23 Nov 2026, from a look at the competition and thinking wider): TripScout counts visa days; with every trip now dated, the map can show the days used in Schengen's 90 in any 180 and other stay limits, from the trips' stops. Useful to long-term travellers and digital nomads.
- **A fog map style** (23 Nov 2026, from a look at the competition and thinking wider): TerraLumen's idea as one of our map styles: the world under cloud, cleared where you've been, so the map fills in as life goes on. Made for short videos.
- **Christmas map extras** (3 Dec 2026, left from the Christmas map, which is built): a bow in place of the star sticker on a wrapped place; the poster, share card and year recap in a Christmas look (they draw the World map's); lit "pillows" of snow, each country its own, if a way is found that keeps the map quick (a lighting filter took 5.5 s a frame); later seasons through the same `seasonStyle` columns.
- **Time capsules** (23 Nov 2026, from a look at the competition and thinking wider): a note (or a photo and a note) sealed on the map until a date: a trip's tenth anniversary, a child's 18th birthday. It opens in the "On this day" email and on the map that day.
- **Then and now** (23 Nov 2026, from a look at the competition and thinking wider): two photos of the same spot years apart, as a moment with a slider between them.
- **E-postcards** (23 Nov 2026, from a look at the competition and thinking wider): send a friend a postcard from one of your photos, free, by email, with your map's link and a way to make their own map. The printed postcards in "Things to sell" can follow. **Widened 26 Nov 2026 (the user's wish):** "while you're on a trip you can send a post card": a "Send a postcard" button on each country's ticket opens a maker with a picture (a selection of images, or upload your own photo), a choice of styles, a message, cool stamps and an address area. It goes by a share link of its own, not by email, and **isn't part of the map** (nothing of it shows on the map, in the album or the stats); whoever opens it can download it to keep forever. **Decided 26 Nov 2026 (the user):** ready-made templates from the art we already have, offered by where the card is sent from (the country's ticket offers its own): **a template for each country** (its poster), **free on every plan**; **a template for each landmark** (its photo, credited on the back, or its 3D model) and **a card from your own photo** (uploaded just for the card, private bucket, never on the map; or one of the map's photos) **on paid plans** (the user wrote "monement": read as monument, i.e. landmark; check if moments were meant). The address area is decorative only, "To:" lines with a name, never a real address. **A lifetime link** (as the slideshows), unless the sender deletes the card or their account. Still suggested, to agree: styles as card designs (vintage linen, a white border, an airmail edge); the back with the message in a handwriting face, a stamp of the place (a landmark model or the poster in a perforated frame) and a postmark with the place and the day; `/postcard/<code>` (the share codes' alphabet, as `/show/`: public, client-only, analytics paused) showing the card turning over, "Download" (front and back as PNGs drawn in the browser on a canvas, like the share cards) and "Make your own travel map, free"; the sender's cards listed to delete or re-link; verified editors only, rate limited like the guess games; a card already sent stays as it is if the sender's plan drops. No email, so Resend's daily quota is untouched. The download draws the buckets' pictures onto a canvas (loaded with `crossOrigin`); the buckets' CORS policy allows the site (the user, 26 Nov 2026), so build on that. **Built 26 Nov 2026** (the user: "ok build the postcards"; docs/API.md "Postcards", docs/SITE-DESIGN.md "Postcards"), all of the above, the styles Classic, Vintage, Airmail and Night; landmarks offered are those with a Commons photo or a 3D model. **Redone 27 Nov 2026** (above, "Built"): a photo across the front, a city's, the wilderness's, a landmark's or your own. Not built: the printed postcards (Things to sell).
- **Flight deals for your "want to go" countries** (23 Nov 2026, from a look at the competition and thinking wider): a monthly email of cheap flights to the countries on your list, through a flights affiliate (as the Travel Desk is). Polarsteps added flight search in 2026; this earns from it without building a booking site.
- **Roots: where your family comes from** (23 Nov 2026, from a look at the competition and thinking wider): mark the countries your ancestors came from (by hand, or from an ancestry test's regions); heritage trips are a big reason people travel, and it belongs on the map of a life.
- **A map made as a present** (23 Nov 2026, from a look at the competition and thinking wider): children build the map of their parents' or grandparents' life (a 50th anniversary, a retirement), then hand it over (the transfer is built) with the poster. A seasonal push in its own right.
- **A legacy contact and memorial maps** (23 Nov 2026, from a look at the competition and thinking wider): name someone to receive your maps when you die, and keep a map as a memorial of a life, shared with family. Handled with care, it's the clearest proof that this is the map of a whole life.
- **Photos sorted by date into trips** (23 Nov 2026, the user's question about uploading a phone's folder): phone browsers often hand over photos without GPS (Android 13+'s photo picker removes it; an iPhone's picker has a Location switch under Options), but the date survives, and every trip now has dates. So a batch of photos goes by GPS, else into the trip covering its day and that day's stop's country, else to "Unplaced photos". Browsers can't pick a folder on a phone; picking many photos already works.
- **Photos on the country maps** (23 Nov 2026, the user's question): a photo's GPS marks its state or province visited, and shows the photo as a dot on the country map (editors only, as positions are private).
- **Collector badges per country** (23 Nov 2026, the user's wish; agreed the same day: "gives us more chances to have them share it"): bronze, silver and gold per country for a share of its landmarks and World Heritage Sites (Italy has about 60), plus more World Heritage tiers (50, 100, 250); each with a share card linking back, for free promotion. **Built 24 Nov 2026** (Build status, "Country collections").
- **A trip's photos by day** (23 Nov 2026; its days and events were built that day): the photos taken each day of a trip under that day, beside its moments.
- **Collections, or life lists** (23 Nov 2026, the user's wishes): one system of ticked lists, each item with a date, a country and a photo or moment, and badges per list: wildlife seen (a panda, a rhino, the Big Five), nature's wonders (the northern lights, a total eclipse, an eruption seen safely, a felt earthquake as a moment rather than a trophy) and great journeys and feats (the Trans-Siberian, the Camino, the Inca Trail; crossing the equator or the Date Line, which the flight log could tick itself). Later, perhaps: real events on a trip's dates from USGS and NASA EONET ("an earthquake near you on 3 June: did you feel it?"). **Decided 24 Nov 2026 (the user):** called **"Life's One Shots"** (the user's name, "Lifes One Shots"); three lists of about 80 animals, 30 of nature's wonders and 40 journeys and feats, a fixed catalogue we curate (each item knowing the countries it's usually seen in, so a country's ticket can say what's been seen there and what's left); each item shown with a credited photo from Wikimedia Commons, as the landmarks are; no disasters for now (no earthquakes, cyclones or twisters, as ticks or moments), but volcanoes are in (an erupting volcano, lava, a crater). The shape agreed in the same talk: a tick records when, where (a country, a pin optional), who on the map saw it (a child's own list on a family's map) and optionally a photo or moment; the equator, the Date Line and the Arctic Circle can tick themselves from the flight log or a trip's stops; badges per list, the celebration screen on a first tick and a share card; nothing in the passport yet (the user, 24 Nov 2026: "dont add anything to the passport yet"); Travel Desk offers (northern lights trips, safaris) and the guides' best months; free on every plan. **Built 24 Nov 2026** (Build status, "Life's One Shots").
- **An animated world map on the home page** (23 Nov 2026, the user's wish): countries filling in and star stickers popping on, as a sample traveller's map; loaded after the hero so the page stays fast, still with reduced motion. The user mentioned "that humming bird": ask which.
- **A new home page: the turning globe** (27 Nov 2026, the user's design, "cheaply and quickly made"): a dark explorer's desk with "Picture Your Travel", four features and "Start Your Travel Map" on the left, the Earth turning on the right with three destination cards whose lines run to their places. **Built: the home page since 29 Nov 2026** (the user's wish: the draft at `/dev/home` with its background picture 19 made the real one; `/dev/home` stays, the home page with other pictures to try). It's one option for a full redesign of the site the user is planning. Claude's suggestions and the user's answers, the same day:
  - its own look rather than the poster style: fine, the whole site is to be redesigned;
  - the stock destination photos stay: the point is a country's photo as the globe turns, not the person's map;
  - **a line saying what the site is** near the title: **done**, under the tagline, the user's choice of words: "One map for a lifetime of travel: every country, photo and trip, kept private.";
  - the buttons wired to real pages and the site's real nav links: **done**, and the tick-list and Countries demo dialogs went;
  - a still picture first and the 2 MB texture after: the user disagreed, so it stays as it is;
  - style bugs: **fixed** ("TRAVEL" breaking onto two lines, the page scrolling on wide screens, the feature labels touching their dividers, the compass logo's dark square, upright tablets getting the wide layout), and the pause button went, the user's wish.
- **Copy or move photos between maps** (25 Nov 2026, the user's wish): travel copies (built 19 Nov) only take photos from a family's map to your own, with approval. Wanted: copy or move chosen photos between maps you own or co-own (no approval: you manage both), and copy to a map you edit (you could upload there anyway). Sending copies to someone else's map would be travel copies the other way round, approved by them. Reuses the travel copies' R2 copy, caps and `copiedFromId`. A move is a copy then a delete (a photo never changes map), so its theme entries, moment links, pin visits and stamp choices on the old map go; videos could move by changing their row alone, as Stream isn't keyed by map. To decide: a paid map's original copied onto an Economy map (Economy keeps a print copy instead; today's travel copies copy every size as it is). **Later** (the user, 26 Nov 2026: kept as a note for another time).
- **Share a slideshow of chosen photos** (25 Nov 2026, the user's wish): pick photos (from the album, a country or a trip), a title and an order, and get a link of its own (`/show/<code>`) that plays them in the slideshow, with no map, no positions and nothing else of the map; the end card invites the viewer to make their own map. Shaped like the guess games (a code and a list of photo ids).**Built 25 Nov 2026** (docs/API.md "Photo slideshows"), with the user's decisions that day: videos included, the show's own title only (never the map's name), no expiry, made from the album, a country or a trip. **Saved since 27 Nov 2026** (the user's wish: "We need to be able to save slide shows. 2, 10, 25 is the amount per tier. And we dont need to save the images again just a link to them"): a map keeps 2, 10 or 25 by its plan (2, 25 or 100 since 29 Nov 2026, the user's wish), each a list of photo ids; the photo album's "Saved slideshows" plays, shares, renames and deletes them.
- **Life's One Shots: several photos, and your own on its card** (25 Nov 2026, the user's wish: a photo or several "of you with" the animal): today a tick takes one of the map's photos. Ideas: several photos (one chosen for the card), uploading straight from the tick's dialog, a photo per traveller on a family's map, and the share card using your own photo instead of the Commons one. The user's decision (25 Nov 2026): it's a photo of you with the animal, said so, and the name stays. **Built 26 Nov 2026** (docs/API.md "Life's One Shots"; the user: "ok finish the one shots", 5 a tick): up to 5 of the map's photos (never videos), the first on its card in the list and on the celebration, all of them in the item's dialog, uploaded straight from the tick's dialog too. Not built: a photo per traveller on a family's map, and the share picture of the lists using your photos (drawing the private bucket's photos on a canvas needs its CORS checked for real first).
- **A slideshow video for Instagram and TikTok** (25 Nov 2026, the user's wish): made in the browser, no server cost: each slide drawn on a canvas at 1080 × 1920 (photos with a slow pan and zoom, the countries' poster title cards, the map filling in, an end card with the logo and the map's link), encoded as an MP4 with WebCodecs (MediaRecorder for older browsers), then shared through the phone's share sheet or saved. No music shipped (licences): people add theirs in the app. A small corner logo on every plan, perhaps removable on First Class; the end card always. The cheaper first step towards "Fly-through video" and the same size as "Story-shaped cards". Wanted (the user, 25 Nov 2026). **Later** (the user, 26 Nov 2026: kept as a note for another time). **Back on 7 Dec 2026** (the user: "finish the tiktok and ig thing"): **[JOBS.md](JOBS.md) job 8b**. **Built 10 Dec 2026** (job 8): "Make a video", "Photo slideshow": up to ten photos from all your years, posters before each country, an opening card with the map and an end card; the site's address in the corner on every plan (not removable), the end card always. A passport video was built with it.
- **Vs mode** (25 Nov 2026, the user's wish): connect with friends by a link (both agree, as challenges), each choosing the map that counts, and compare everything all-time: countries, the UN's 193, continents, landmarks, World Heritage Sites, One Shots, badges, distance, days away, flights. Several people; each category gives gold, silver and bronze, and a medal table ranks the group; two people see a head-to-head. Counts and badge names only, never the map or photos (places side by side only with the other's consent). A share card of the medal table. A cheap first version: the travellers of a family's map against each other, from the per-traveller stats. Reuses the friends challenges' join codes and map choice. **Decided 26 Nov 2026 (the user):** at most 8 people in a comparison. **Built 26 Nov 2026** (docs/API.md "Vs mode"): `/vs`, a comparison's page with the medal table, every category (head to head for two), the badges only some have, and a share card of your own medals; reached from the statistics panel and the challenges page. Not built: the family map's travellers against each other, inviting by email, the starter removing someone.
- **Share links that preview the map itself** (26 Nov 2026, from the site audit, `docs/audits/AUDIT-2026-11-26.md`; **built 29 Nov 2026**, "Sharing links: one share dialog and link previews" above): a `/shared/…`, `/show/…` or `/guess/…` link pasted into WhatsApp or iMessage shows the site's own title and picture today (the app shell's head), never the map. The API could serve that page's head (the map's or show's name, its counts, a picture of the map drawn as the share card is) to link-preview bots, so every shared link advertises itself. Needs the API on `api.<domain>` and a cached picture per link. **How, suggested 29 Nov 2026** (the user asked how, after the share dialog was suggested): link-preview bots (WhatsApp, Facebook, X, Telegram, Slack, Discord, iMessage) read the page's `og:` tags and never run JavaScript. On Apache (`.htaccess`), a request whose User-Agent is one of them, for `/shared/`, `/challenges/join/`, `/vs/join/`, `/show/`, `/postcard/` or `/guess/`, is redirected to an API route that answers a small page with that link's own title, description and `og:image` (bots follow the redirect; people never see it); on Netlify, where `_redirects` can't match a User-Agent, those paths go through the API as `/api/*` does. The picture: a 1200 × 630 PNG drawn on the server (Satori and resvg, `@vercel/og`; the map from `countryShapes.json`), kept in the public bucket per link and redrawn when what it shows changes. Each shows only what the link's page shows to someone signed out: a challenge's title, starter's first name and dates; a map's name, its countries coloured and counts; a postcard's front; a slideshow's title and count (never a private photo); Vs mode's and a guess game's titles.
- **An admin overview** (26 Nov 2026, from the site audit): the admin dashboard is links and contact forms. A first screen with sign-ups (day, week), verified and active accounts, maps, photos and storage used, paying members by plan, gifts bought and redeemed, referral rewards, and the last runs of the two daily crons (emails sent, files cleaned, failures), so a problem shows without opening Vercel's logs. **Built 26 Nov 2026** (the user: fix the audit's admin items; docs/API.md "Admin"): the dashboard's "Overview" card with every one of those, the daily jobs flagged when one had a problem or is late, an email to the admins when one fails, and `/admin/gifts` for gift codes and referral rewards.
- **An unlimited plan** (25 Nov 2026, the user's wish: "a tier for adding any amount of anything"): a fourth plan above First Class (a name in the theme: "Private Jet"?), about twice its price: no photo cap per country, unlimited maps, no storage cap, under a fair-use line in the terms. The real cost is video (Cloudflare Stream bills stored minutes); photos are cheap on R2. Or instead: First Class with no photo cap, and storage sold as an add-on like extra maps. A top plan also makes First Class look the sensible choice.
- **Creators' cut and their own page** (7 Dec 2026, the same talk): on top of the free membership, a share of what their followers pay in the first year (e.g. 30%, paid monthly, after refunds), and a page where a creator sees their code's sign-ups, free months and paying members (the admin's promo codes page has the counts already). A free account alone pulls small creators who'd use the map; a cut pulls those who earn from their posts. Needs the creator agreement changed and a way to pay out (Stripe Connect, or by hand at first). **Decided 7 Dec 2026 (the user):** a flat $5 for each follower who signs up with the creator's code and pays for Business, $10 for First Class, on top of the creator's free First Class (not a share of the year), paid only once we've earned it back ("after 1-2 months"). Suggested: once the follower has made two monthly payments or one yearly one, and the last is past its 14-day refund window; monthly, by hand at first. The creator agreement changes once the payouts are built. **The plan: [JOBS.md](JOBS.md) job 6.**
- **Tags on photos and videos, and a search of them** (7 Dec 2026, the user's question: "should we add tags to images and videos? so people could search by tags for images that match a theme"): a search box on the photo album that finds photos by what the map already knows about them (country, landmark, trip, year, a moment's kind such as a safari, dive or beach day, a One Shot's animal, the caption's words, the monthly themes entered), plus tags an editor adds: free text with suggestions (sunset, food, beach, family…), on one photo in the viewer or on many at once in the album. The results feed what's made from photos: "Play these" as a slideshow, a shared slideshow, a postcard's "Your photo", and the monthly theme's photo picker (photos tagged with the theme's word first). Tags are the map's, seen by whoever can see the photo (never hidden ones by viewers), and go with "Your data" and travel copies. Labels read from the picture itself (on the device, or a paid service) only later, if people don't tag. Claude's suggestion: free on every plan, as it makes a big map more worth keeping. **The plan: [JOBS.md](JOBS.md) job 11** (7 Dec 2026, the user: tags in a menu of their own that opens, never taking room in a gallery; visitors search them too; only owners, co-owners and editors change them; talked over as it's built).
- **A daily landmark game** (7 Dec 2026, Claude's suggestion when the user asked what else could help reach 1,000 paying members; **agreed**, the user: "i love the daily landmark game we should def include that"; [JOBS.md](JOBS.md) job 16): a public page, no sign-up: each day one landmark as its turning 3D model, guess the country in six tries, each wrong guess saying how far and which way; then a result in coloured squares to paste into chats, as Wordle's, with the site's link. With 885 models it runs for years, and no rival has them. It spreads through group chats on its own, and feeds the "Can you name this landmark?" posts. **Built 9 Dec 2026** at `/daily` ([JOBS.md](JOBS.md) job 16's done note): the model is the still picture the country maps draw, not turning (a turning one would need each model rendered from several sides), and the 20 models whose name gives their country away are left out, as the name is the hint after the third miss.
- **The Schengen counter as a public page** (the same talk; widening "A Schengen and visa days counter"): a free page with no sign-up counting the days used in any 180 from dates typed in; signing up keeps them as trips. The EU's new border checks keep it a common search for British, American and Australian travellers.
- **The photo scan from a folder, as a first step** (the same talk; "Photo scan", under Big; **a priority**, the user, 7 Dec 2026: "we need to make it a priority to finish the photo scan thing"; [JOBS.md](JOBS.md) job 17): the Polarsteps import already reads a folder in the browser, and the uploader already reads where and when a photo was taken. A first version picks a photos folder on a computer, reads only those two things, uploads nothing, and fills in the countries and first visits; then offers to upload each country's photos. Phones after, once we've checked what each phone's picker keeps of the location. **Built 10 Dec 2026** at `/scan` ([JOBS.md](JOBS.md) job 17's done note). Still to come: phones, trips suggested from the photos' dates (below, "Photos sorted by date into trips"), and a whole photo library ("Photo scan", under Big).
- **National parks as a collection** (the same talk): the US's 63 national parks as a ticked list with stamps and badges, a big hobby in America; other countries' parks later. Never use the name of the parks' own stamp-book programme.
- **Gift codes in bulk for businesses** (the same talk): travel agents, tour operators and wedding planners buy 10 to 500 years of Business or First Class at a lower price per code, to give their customers ("a year of your travel map with every honeymoon booked"). Every code redeemed is a paying member. A one-off Checkout with a quantity, the codes emailed as a list, and the admin's gifts page listing them.
- **A lifetime plan for the first members** (the same talk; to weigh against "A founding member's price", which the user agreed to on 7 Dec 2026; this one isn't decided): Business for life at one price (say £149), for the first 200 only. Money in hand early in the year, and each one counts as paying. The risk is storage for ever: photos only (cheap on R2), never videos.

**Big**
- **Photo scan:** reads the person's photo library and fills in the map from where the photos were taken: years of travel on the map in minutes. The strongest reason to sign up.
- **Fly-through video:** the map flying through a trip or a year (Polarsteps' Trip Reels). Very shareable, heavy to build.
- **Other languages:** Spanish, French, German and Dutch.
- **A honeymoon fund on the couple's planned trip** (23 Nov 2026, from a look at the competition and thinking wider): guests give towards the couple's honeymoon (its stops, a night, an experience) through the site, with the trip's page as the registry; the couple's map then carries it. Like Honeyfund, but with the trip and the map. Takes a cut, through Stripe.
- **Write my trip's story** (23 Nov 2026, from a look at the competition and thinking wider): an AI draft of a trip's story from its stops, dates, photos' places and moments, for the photo book and the share text, edited by the person. Polarsteps has AI itineraries; this fits keepsakes, not planning.
- **Sponsored challenges** (23 Nov 2026, from a look at the competition and thinking wider): a tourism board pays for a challenge ("five of Portugal's World Heritage Sites this year") with a prize; the friends challenges and the landmark ticks are built.
- **A bucket list** (10 Dec 2026, the user's wish, in place of "a couple's shared bucket list": for solo, couple and family maps alike; **built** the same day): the map's own list of things to do, in its own words ("swim with dolphins", "climb Kilimanjaro"), written and changed on a page of its own off the map, and ticked off from the map. An item may have a place (a country, a landmark) or none, as dolphins are in many places. Ticking one asks when, where (a pin on the map where it was done) and who, and takes photos (the map's own or new uploads), tagged as the item's, so its progress can be seen with its photos. A map with a list gets more badges: the first one done, half way and all done, and more as it goes, as the list will change a lot. A special share for an item done: "I ticked something off my bucket list" (the user, the same talk). **No automatic "Done it?"** when the map gets an item's place (the user: people will enjoy ticking it off themselves). **Built 10 Dec 2026** (docs/API.md "Bucket list"): the page at `/bucket-list` (and each map's `/maps/:mapId/bucket-list`) to write, change, order and delete the list; the map's "Bucket list" stamp to tick things off, a tick being a moment with its day, place, exact spot (a gold pin with a tick), trip, people, photos and story, offering to mark its place visited; a celebration and "Share a picture" ("Ticked off my bucket list", its photo as a print) on the tick and on each thing done; the photo viewer saying a photo is a bucket list one; eight badges (1, 5, 10, 25, 50 and 100 done, half way and all done on a list of 10 or more).
  **Maybe** (Claude's ideas from the same talk; the user isn't sure, so not built):
  - each item for everyone on the map or named travellers ("Luka: see a volcano"), with "Me too", the ones everyone wants first (the old couple's idea);
  - an optional "by" date, or an age from the traveller's date of birth ("before I'm 40"); the top few as "Next up";
  - a starter list to pick from, so it never starts blank: the One Shots' catalogue and more experiences (a hot-air balloon, the Northern Lights, learning to dive); a One Shot's card with "Add to my bucket list";
  - "Where to go next" becoming the bucket list, with tabs "Things to do" and "Places" (the "want to go" countries), instead of a stamp of its own;
  - a planned trip's page and countdown saying what's on the list there ("While you're in Kenya: see a lion"); the Travel Desk offering tours that match an item (affiliate);
  - a picture "12 of 40 done on our bucket list", and the list on share links;
  - a badge for each year with something ticked off;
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

  It covers most of this list: the poster, prints of the country posters, the logo shop, printed postcards and the map on more things. **The plan: [PRINT-SHOP.md](business/PRINT-SHOP.md)** (29 Nov 2026, the user's request).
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

**Decided (16 Nov):** the proposed values stay, as built (all in the tiers constants file):
- **Photos per country:** 30, 200 and 1,000.
- **Ad rates:** a card every 12 photos on Economy maps, and every 24 for non-paying viewers of Business maps.
- **Video limits:** 3 minutes, 500 MB, 20 per country.
- **Storage safety nets:** 50 GB and 200 GB.

Still to decide (each is also in [WAITING-ON-YOU.md](WAITING-ON-YOU.md), with what the code does until then):
- ~~**First Class extras:**~~ **Passport covers decided (16 Nov):** a cover per plan, the map owner's: Economy burgundy and gold, Business navy and silver, First Class black leather and gold with a double frame (built; restyled the same day as a real passport: leather grain, foil stamping, a raised crest, the e-passport mark). **Still to choose:** First Class's extra map styles (the Pricing page marks them "soon").
- ~~**Influencer terms:**~~ **Decided (16 Nov):** creators get two years free; their followers get their first month free on the paid plan they choose, with a card up front (two months since 9 Dec 2026). What's asked of a creator in return is agreed (16 Nov): [docs/business/CREATOR-AGREEMENT.md](business/CREATOR-AGREEMENT.md).
- **Partners:** which affiliate partners and which print partner.
- ~~**First country pages:**~~ **Decided (16 Nov):** Spain, France, Italy, Portugal, Greece, Turkey, Ireland, the Netherlands, Germany, Croatia, Iceland, the USA, Canada, Mexico, Morocco, Egypt, Japan, Thailand, Australia and New Zealand.
- **Themes:** who writes the year of monthly themes.
- **VAT:** UK VAT decided (29 Nov 2026: not registered until £90,000 turnover). Still open: EU sales, handled yourself through the EU's non-Union OSS scheme or by a merchant of record.
- **Moments:**
  - the starter list of kinds and their stamp icons;

## Risks

- **Small affiliate income at first.** Traffic has to come from the country pages, and SEO takes months.
- **Affiliate programmes may turn down a new site.** Apply once the first country pages are live.
- **The no-tracking promise is part of the pitch.** Adding an ad network script later would need a consent banner and would break that promise, so revisit the pitch before ever doing it.
- **Writing culture and seasons for ~200 countries is a lot of work,** and errors are public. Publish in checked batches, each page with a "last checked" date.
- **Video costs** grow with First Class use (Cloudflare Stream bills per minute stored and watched); each minute belongs to a paying member, but watch the bill.
- **Unlabelled influencer posts** are the site's problem as well as theirs. Make labelling part of every agreement.
- **VAT on EU sales** applies from the first sale. Sort it out before taking EU payments.
- **Friends challenges show counts to other people.** Keep them opt-in, counts only.
