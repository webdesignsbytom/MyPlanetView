# Our own adverts: the designs

A draft for your OK (29 Dec 2026). No more adverts get built until it's agreed; the open questions are in section 6. Where adverts go, who sees them, and the size of every place's box: [PLACEMENTS.md](PLACEMENTS.md). The partners and advertisers: [ADS-AND-AFFILIATES.md](ADS-AND-AFFILIATES.md).

## 1. The first rule

**Every advert fits every box it can appear in, at every screen size** (the boxes: [PLACEMENTS.md](PLACEMENTS.md) sections 3 and 4): nothing cut off, nothing spilling out, no empty gaps, and every advert the same size as any other in the same place. So any advert can go in any slot.

Then, in every box:
- The words and the button are the easiest things to see.
- Each advert has a hook, real information and a button.
- The words are the same on every screen, except on a phone on its side, where every box takes a very small advert of its own (the Strip) that fits on the screen.
- An advert never scrolls inside its box and is never taller than the screen.

## 2. The looks

Each set has its own look, so no two sets look the same. All are built from the site's own parts and pictures.

| Set | Adverts | Look | State |
| --- | --- | --- | --- |
| **Shop** | Poster, framed poster, canvas, mug, postcard | The share cards' tickets, as the gift's, in turn cream, "Admit one" burgundy and navy (the gift last, navy); the product drawn as the shop draws it; the stub's numbers from the shop's own products (sizes, the biggest, frames, layouts); "From" the catalogue's lowest price beside the button | Fitted to every box (31 Dec 2026, the user: "do all the shop ones"); pictures in every box in `Advert Images/shop-adverts/`. Not yet in the places: until then a shop card not filling a box keeps the navy banner |
| **Plans and deals** | Business, First Class, founding members' price, pay yearly, free trial, gift | The share cards (`/dev/share-cards`): tickets in turn cream, navy and "Admit one" burgundy; the two upgrades, Business and First Class, both "Admit one" (the user, 31 Dec 2026: "unify the styles to be like these") | Approved. Fitted to every box (`HouseTicketFill`), and the gift's pictures in every box approved (the user, 29 Dec 2026: "those all look great"; `Advert Images/gift-advert/`). The gift is in every place (30 Dec 2026), and the other five are dealt into the places too; their pictures in every box are in `Advert Images/plans-and-deals-adverts/` (31 Dec 2026) |
| **Features** | Passport | A page of the passport book (`HousePassportFill`): Business's navy cover round a cream visa page, the hook in a country's red lettering, Japan's entry stamp and three landmark stamps; wide boxes the book open | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Scrapbook | A kraft journal page (`HouseScrapFill`): binder holes, the hook handwritten, three landmark models stuck on as stickers, a clipped "Good to know" note | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Daily landmark game | The daily game itself (`HouseGameFill`): its landmark model and How to play's rules | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Vs mode ("Who's been to more countries?") | The travel showdown's scoreboard (`HouseShowdownFill`): "You" and "A friend" either side of the Vs stamp, three example scores with medals and share bars | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Challenges ("Race your friends to new countries") | A challenge's own ticket (`HouseChallengeFill`): the chequered-flag stub, its fields, a made-up leaderboard with medals | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Bucket list | The bucket list page's own look (`HouseBucketFill`): its cream paper, the hook with the gold swash, a sample of the list's navy tickets (the done one stamped), its points; a list item the page's empty ticket | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Trips | A trip on its map (`HouseTripFill`, its map `HouseTripMap` loaded apart): the planner's coloured map zoomed on an example trip, its numbered stops and route, the luggage-tag countdown, the words in the trip page's navy card with the planner's route row | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Bringing your Polarsteps trips over | The import page itself (`HouseImportFill`): its royal navy to the edges, its gold title with the swash, its three cream step cards (the download, what comes over ticked, on your map) and its promise line; Polarsteps named in words only | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/` |
| | Make your own map (people viewing a shared map) | The map itself (`HouseOwnMapFill`): the map page's sea to the edges, the whole world from the home page's map pictures with about 17 example countries in the map's colours (the rest plain land), the words written on the sea, the home page's points | Approved (the user, 31 Dec 2026: "yes the looks work for me"). Fitted to every box and dealt into the places (`HOUSE_FILL_CARDS`); its pictures in every place in `Advert Images/feature-adverts/`. It follows a shared map's style (starry night, old map) as the map page does |

Each feature advert is drawn the way the feature looks on its own page. I look at that page before drawing, and show you one before going on to the next.

## 3. Rules every design follows

- The site's own parts and pictures only; nothing downloaded or made up.
- The main button is the site's burgundy button with the plane arrow (`PlaneArrow`); choices are the blue buttons.
- Photo frames are white or none; never a gold or yellow ring on a photo.
- No red or burgundy lines, borders or outlines.
- No white corners or edges: each advert draws its own ground to its edges.
- It looks the same on light and dark pages (the trip page has both): each advert brings its own ground.
- No movement with reduced motion on. It works with an ad blocker. Analytics hears only which card was shown or chosen.
- One link with a clear name; reachable by keyboard in the viewers and slideshow, and announced there like a slide.

## 4. How each design is checked, and the order of work

**The checks:**
- **The test page** (`/dev/house-cards`) shows every advert in every box:
  - the grid strip at 660 and at a trip page's width;
  - phones upright at 320, 390 and 500 wide;
  - the viewer on a laptop;
  - a phone on its side;
  - the slideshow at 1920 × 1080.
- **Your pictures:** the same set, in the one Advert Images folder, named `<advert>-<place>-<screen>-advert.png`, each showing only the advert.
- **Automatic tests:** for every advert in every box, nothing spills out, and the words and button sit inside the box.

**The order of work:**
1. We settle the size of every box together, and you agree this plan (the user, 29 Dec 2026: "we are going to figure out all the sizes i like for adverts like we are doing now, then redo adverts we made to fit the sections we have"). **Done** (29 Dec 2026): every place, box and shape is in [PLACEMENTS.md](PLACEMENTS.md), the last ideas answered ("no at all 3").
2. I build the shared frame that takes the shapes, plus the advert in the photo viewer, full screen and the slideshow (halfway and at the end), all with one advert: the passport page. You get pictures of it in every box. **Done for the ticket adverts** (29 Dec 2026, with the gift advert in place of the passport page, at the user's wish; approved): the frame fills any box, shown on the real pages in every box. Showing it in the places themselves is still to build.
3. I fit the approved shop, plans and deals adverts to the frame, and show them. **The plans, deals and gift done; the shop's five fitted and shown** (31 Dec 2026), to go in the places at your word.
4. I draw the other eight feature adverts one at a time, showing each before the next, then the very small Strip adverts for a phone on its side.
5. Then the tests, the docs (`docs/API.md`, ADS-AND-AFFILIATES, CODEBASE-NOTES) and the credits for the 12 small travel photos the Business and First Class adverts use.

## 5. Decided (29 Dec 2026)

- **An advert never covers the whole gallery:** in a country's gallery on a computer it's at most two rows of photos tall; on a phone, as many rows as come nearest half the screen. (Three rows, chosen first, filled a whole panel.)
- **Adverts show in the photo viewer and full screen,** at the same spots as in the gallery.
- **The slideshow has two:** one halfway, up for a photo's time, and one at the end, up for twice a photo's time. The end one is its own slide before the end card; the end card has no advert ("the end card and the advert shouldnt be the same thing").
- **A trip's gallery on a phone is one row taller** than a country's (four rows on a Pixel 7).
- **A trip's gallery on a computer:** the advert takes half the row and is four rows tall (511 × 680), with photos beside it ("yes thats a good size. the advert doesnt fill the view"). If too few photos follow it to fill the space beside it, the space is left empty.
- **On a tablet held upright** a country's gallery is three rows tall (336 × 336), and a trip's advert takes three of the row's four photos, four rows tall (510 × 680, the computer's box: "make it 4 rows").
- **On a phone the viewer and the slideshow fill the screen,** with nothing behind them showing; a slideshow photo has no padding round it, and on a phone on its side the slideshow's bars are half height.
- **No advert scrolls inside its box** ("adverts should not scroll"), **and on a phone on its side every box takes a very small advert of its own that fits on the screen:** the galleries (717 × 281, 733 × 344: "these 2 need to be the edge cases"), the viewer (829 × 282) and the slideshow (859 × 293).
- **The photo album gets adverts like the other galleries; the scrapbook gets none** ("i dont think we need to do the scrap book"). On a phone the album fills the screen; on a phone on its side its gallery has no advert, as its photos get only 821 × 147 ("no advert on sideways phone gallery if it really wont fit").
- **Who sees adverts** stays as the rules say ([PLACEMENTS.md](PLACEMENTS.md) section 2): anyone who pays sees none, so no Business member is ever shown an upgrade.

## 6. Questions for you

None open (29 Dec 2026).
