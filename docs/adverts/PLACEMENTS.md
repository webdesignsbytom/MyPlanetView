# Where adverts go, who sees them, and their sizes

The one place for where adverts show, how often, who sees them, and the size and shape of the box in each place. The other advert docs, in this folder:
- [ADVERT-DESIGNS.md](ADVERT-DESIGNS.md): what each of our own adverts looks like.
- [ADS-AND-AFFILIATES.md](ADS-AND-AFFILIATES.md): the partners and the advertisers who pay.

The code: `client/src/hooks/useGalleryOffers.js` (which slot gets which card) and `client/src/utils/plans/houseCards.js` (our own adverts).

## 1. The places

| Place | What it is | How often | Built? |
| --- | --- | --- | --- |
| **A country's photos** | Its gallery in the country's panel on the map: a strip across the whole row | After every 12 photos. On a Business owner's map, every 24, for viewers who don't pay | Yes |
| **A trip's photos** | The gallery on the trip page, as above | As above | Yes |
| **The photo album** | The album's photos (the map's Photo album), like the other galleries (the user, 29 Dec 2026) | After every 12 photos, as above; none on a phone on its side | Yes |
| **The album's country and trip cards** | "By country" or "By trip" in the album: a card for each, and one of ours among them (the user, 29 Dec 2026, choosing idea 4 of section 5: "i like 2 rows") | At the end of the second row of cards, then every 12 cards (the user, 29 Dec 2026) | Yes |
| **The photo album as a list** | The album's photos as a list ("A list", beside "Tiles"; a phone has no list) (the user, 30 Dec 2026: "one as wide and tall as a list item") | After every 12 photos, as the tiles | Yes, as a Slim advert (section 4; 30 Dec 2026) |
| **The photo viewer** | The window a photo opens in from a gallery, with Previous and Next under it (decided 29 Dec 2026) | At the same spots as its gallery: flicking past the 12th photo, the 24th… | Yes |
| **Full screen** | A tap on the photo in the viewer, or on a photo in the album: the photo on black, filling the screen (decided 29 Dec 2026) | As the viewer | Yes |
| **The slideshow** | Full screen | Two in each show (the user, 29 Dec 2026: "simplify"): one halfway, up for a photo's time, and one at the end, its own slide just before the end card, up for twice a photo's time. The end card itself has no advert: "the end card and the advert shouldnt be the same thing". The middle one only in a show of 6 photos or more | Yes |
| **The year in travel** | Its slides, with Back and Next: an advert slide of its own just before the last, the share card (the user, 29 Dec 2026, agreeing idea 3 of section 5) | Once in each | Yes |
| **The Travel Desk** | Its brochure rack, partners' offers for a place. Until partners join, our own: a feature to try for that place, such as planning a trip there on your map (the user, 29 Dec 2026, agreeing idea 1 of section 5: "a advert to plan a trip to france isnt real an advert its more of a feature"). **But the desk is hidden until partners join**: its button shows only when there are partners' offers for the place (the user, 29 Dec 2026: "alot of that stuff needs to be hidden until we actually have real advertisers to use the space"), so ours there wait for the partners too | A brochure's place | No |
| **"Print or download"** | "Print them" under the download, the printers' offers. Until partners join, our shop: the map or the country as a framed poster or canvas, the printed postcard (the user, 29 Dec 2026, the same). Its dialog keeps room round it on a phone (the user, 29 Dec 2026: no to filling the screen) | A brochure's place | Yes, with the gift advert: the shop's poster, canvas and postcard adverts aren't drawn to fit a box yet |
| **The country guides' cards** | Partners' places only | — | Never ours (the user, 29 Dec 2026: "no"). Until partners join the whole "Plan your trip" banner is hidden, its Travel Desk with it (the same day) |

The scrapbook has none (the user, 29 Dec 2026: "i dont think we need to do the scrap book"); its photos open in the full screen view, which has them.

**What fills a slot:** a partner's offer that fits it comes first, and an advertiser who has booked the slot comes before that. Otherwise it gets one of our own adverts, so no slot is ever empty (the user's rule, 29 Dec 2026). A partner's card says "Ad"; ours are marked as ours, never "Ad".

## 2. Who sees them

| Who's looking | What they see |
| --- | --- |
| **The map's owner, on the free plan (Economy)** | The shop's products (poster, framed poster, canvas, mug, postcard) and gifts half the time. Otherwise the plans (the founding members' price while places are left, else Business; First Class), the games (the daily landmark, challenges), or a part of their map they haven't opened yet |
| **Someone signed in, on another person's free map** (or a Business owner's, if they don't pay) | The plans, the deals (paying yearly, a gift) and things to try on their own map, a third each |
| **Someone signed out, on a share link** | The plans, the deals (paying yearly, the free trial, a gift) and what the site does, a third each. Anything that needs an account opens the sign-up page |
| **Anyone who pays** (Business or First Class) | Nothing: no advert slots at all. So nobody on Business is ever shown Business's advert (the user's rule, 29 Dec 2026) |

- **By map:** Economy maps show adverts to everyone viewing them. A Business owner's map shows them only to viewers who don't pay, every 24 photos. First Class maps never show any.
- **The partners' places:** the country guides' cards are for everyone, the Travel Desk for everyone on every plan, and "Print or download" for whoever opens it (a map's editors). Our own in the Travel Desk and "Print or download" show to everyone who opens them, paying members too (the user, 29 Dec 2026: "these are specific adverts that would always be shown to people and are under no obligation to buy anything and only see it if they click on something clearly trying to sell them something"; a feature to try and the shop are "kinda the same").

## 3. Sizes

**The place sets the box, and every advert fills it exactly**, whatever kind it is. So any advert can go in any slot ([ADVERT-DESIGNS.md](ADVERT-DESIGNS.md), the first rule).

These were measured on 29 Dec 2026 on five screens, in screen pixels. The pictures, a big labelled box in each place, are in `WorkTop/Design Files/MyPlanetView/Advert Images/` (the first ones moved by the user into its `ad-placement-templates/` folder; new ones go in the main folder), named `ad-<panel open>-<device>-<position>.png`: the panel `country-panel`, `trip-page`, `photo-album`, `photo-viewer`, `full-screen-photo` or `slideshow`; the device `desktop`, `tablet`, `tablet-sideways`, `phone` or `phone-sideways`; the position `gallery`, `photo-area`, `whole-screen` or `slide` (e.g. `ad-trip-page-desktop-gallery.png`).

| Place | Computer (1440 × 900) | Tablet (810 × 1080) | Tablet on its side (1080 × 810) | Phone (Pixel 7, 412 × 839) | Phone on its side (863 × 360) |
| --- | --- | --- | --- | --- | --- |
| **A country's photos** | 659 × 439 | 336 × 336 | 606 × 404 | 370 × 370 | 717 × 281 |
| **A trip's photos** | 511 × 681 | 510 × 680 | 475 × 633 | 330 × 440 | 733 × 344 |
| **The photo album** | 599 × 599 | 576 × 576 | 423 × 476 | 370 × 416 | None |
| **The photo album as a list** | 1198 × 90 | 576 × 122 | 846 × 90 | None (no list) | None (no list) |
| **The album's cards** | 423 × 257 | 236 × 602 | 506 × 309 | 180 × 280 | None |
| **The Travel Desk** | 274 × 289 | 360 × 289 | 274 × 289 | 338 × 289 | 387 × 289 |
| **"Print or download"** | 227 × 331 | 227 × 331 | 227 × 331 | 338 × 312 | 227 × 331 |
| **The photo viewer** | 1374 × 766 | 744 × 946 | 1014 × 676 | 378 × 753 | 829 × 282 |
| **Full screen** | 1440 × 900 | 810 × 1080 | 1080 × 810 | 412 × 839 | 863 × 360 |
| **The slideshow** | 1100 × 682 | 726 × 857 | 996 × 587 | 408 × 652 | 859 × 293 |
| **The year in travel** | 802 × 509 (inside the slide's box; the stage 854 × 561) | 736 × 509 | 854 × 561 | 370 × 694 | 821 × 231 |

Tablets use the computer's layout (the site's phone layout is for screens under 768 wide or under 500 tall), so their galleries follow the computer's rules. A phone on its side uses the phone's, but every box on it takes a Strip advert that fits on the screen (section 4).

How each is worked out:

| Place | Computer and tablet | Phone |
| --- | --- | --- |
| **A country's photos** | The full row, at most two rows of photos tall; three on a tablet held upright, where the panel is narrow (three photos to a row, 336 across) | The full row, as many rows as come nearest half the screen (three on a Pixel 7). On its side, the full row as tall as the part of the panel you can see, so it fits on the screen |
| **A trip's photos** | Half the row (three of six photos), four rows tall, with photos beside it; on a tablet held upright three of its four photos, also four rows tall | One row more than a country's; on its side, the full row as tall as the screen shows |
| **The photo album** | Half the row on a computer or a tablet on its side (three of six photos, two of four), as many rows as fit in the part of the album you can see, at most the trip page's height. On a tablet held upright, where the album is three photos across, the full row, about square (four rows). Its photos are 4:3, so its rows are shorter than the other galleries' | The album fills the screen (the user, 29 Dec 2026). The full row, the rows nearest half the screen (three on a Pixel 7). On its side none: its title, search and buttons leave the photos only 821 × 147, too short for any advert (the user, 29 Dec 2026: "no advert on sideways phone gallery if it really wont fit") |
| **The photo album as a list** | One list item: the list's full width, one row tall (the user, 30 Dec 2026), photos above and below it. Measured 30 Dec 2026 (`ad-photo-album-<device>-list.png`; a tablet held upright stacks each row's words, so its rows are taller) | None: a phone has no list |
| **The album's cards** | Two cards wide, one tall, at the end of the second row (the user, 29 Dec 2026: "lets have it 2 wide"; one card, 206 × 257, was too small for an advert). On a tablet held upright, one column of cards, so two cards tall, as on a phone | One card wide, two cards tall (the user's pick, 29 Dec 2026: "i like 2 rows"; one card, 180 × 135, is too small). On its side none: two cards tall is 406 × 618, and the album shows only 821 × 147 |
| **The Travel Desk** | One brochure on a shelf | The same |
| **"Print or download"** | One brochure under "Print them" | The same. On its side the dialog has room round it, so the brochure runs past the screen's foot (kept: the user said no to filling the screen) |
| **The photo viewer** | The screen's width less 66 (at most 1,600) by its height less 134 | The viewer is the whole screen, nothing behind it showing (the user, 29 Dec 2026): width less 34 by height less 86; on its side, height less 78 |
| **Full screen** | The whole screen. The photo's title and close button sit over its top, back and forward over its bottom corners | The same |
| **The slideshow** | The slide's area inside the player, at most 1,100 wide | The player is the whole screen and a photo fills its slide with no padding round it; on its side the bars above and below are half height (the user, 29 Dec 2026) |
| **The year in travel** | The slides' stage, as big as the share card's | It fills the screen (the user, 29 Dec 2026). As much of the stage as the screen shows under the title, with Back and Done still in sight under it: the stage runs past a phone's screen. On a computer the advert draws inside the gold-edged paper box every slide draws in (the user, 2 Jan 2027: "do 2"), about 802 × 509: a travel offer's brochure sits in its middle at the slideshow's size with "No ads with Business" under it, inside the box; our own cards fill it. Phones and tablets have no box, as for the other slides |

**An advert never covers the whole gallery** (the user, 29 Dec 2026: "i dont like the ads blocking out the entire gallery"). Three rows filled a country's panel on a 1440 × 900 screen and a phone's whole screen, so a gallery's advert is at most two rows tall on a computer and about half the screen on a phone, always ending where a row of photos ends.

**The trip page's half row** (the user's idea, 29 Dec 2026): the advert takes the left half of the row and photos fill the right half beside it (`ad-trip-page-desktop-gallery.png`). Tried with the cream Business advert as it's drawn now (`ad-trip-page-desktop-gallery-business-cream-test.png`): at 511 wide it comes out about 760 tall, four and a half rows, and its eight photos shrink to tiny. Four rows (511 × 680) take it with nothing left out once its spacing is tightened (smaller gaps and margins, slightly smaller numbers: about 90 saved), though its photos stay small in one row; or, without its strip of numbers (about 170), with room for bigger photos. To fit three rows (511 × 511) it would also lose its photos and some padding. **Four rows, then** (the user's OK, 29 Dec 2026: "yes thats a good size. the advert doesnt fill the view"). If fewer photos follow the advert than fill the space beside it, that space is left empty (the user, 29 Dec 2026). The photos beside it don't count towards the next advert, which comes 12 photos after them, so on a computer two full rows of photos lie between two adverts and they never come one under another (the user, 29 Dec 2026, agreeing; the same in the album, where its advert takes half the row). On a tablet held upright the row holds four photos, so the advert takes three of them, four rows tall: 510 × 680, the computer's box, so one advert layout serves both (the user, 29 Dec 2026: "this can be one col wider", then "make it 4 rows"; `ad-trip-page-tablet-gallery.png`).

What the numbers show:
- **Phones:** the galleries' box is a square of about 330 to 370 (a trip's a row taller). The viewer, full screen and the slideshow are nearly the whole screen: 378 to 412 wide and 652 to 839 tall.
- **Computers and tablets on their side:** the boxes run from a tall half row (475 × 633, 511 × 681) through a wide strip (606 × 404, 659 × 439) to the big wide screens (1014 × 676 up to 1440 × 900).
- **A tablet held upright:** a country's gallery is a square (336 × 336), everything else is tall.

## 4. The shapes

Every box above is one of six shapes, so every advert has six layouts:

| Shape | Where | Layout |
| --- | --- | --- |
| **Square** | The galleries on a phone (about 370 × 370 for a country's; a trip's is a row taller, 330 × 440) a country's on a tablet held upright (336 × 336), and the album's on a computer and a tablet held upright (599 × 599, 576 × 576) | Words and button first, the picture in the room left beside or under them. The smallest box, so it carries the fewest words |
| **Upright** | The viewer, full screen and the slideshow on a phone or a tablet held upright, the year in travel on a phone (370 × 694), a trip's gallery on a computer or a tablet (511 × 681, 475 × 633, 510 × 680), and the album's on a tablet on its side (423 × 476) | Words at the top, the picture in the middle taking whatever room is left, the button at the bottom |
| **Wide** | A country's gallery on a computer or a tablet on its side (659 × 439, 606 × 404), the viewer, full screen and the slideshow on a computer or a tablet on its side, the year in travel on a computer or a tablet (854 × 561, 736 × 509), and the album's cards (423 × 257, 506 × 309) | Words and button on the left, the picture on the right at the box's full height |
| **Strip** | Everything on a phone on its side: the galleries (717 × 281, 733 × 344), the viewer (829 × 282), the slideshow (859 × 293), full screen (863 × 360) and the year in travel (821 × 231) | A very small advert of its own that fits on the screen, made just for these boxes (the user, 29 Dec 2026): still to be designed |
| **Card** | The album's country and trip cards on a phone or a tablet held upright, two cards tall (180 × 280, 236 × 602), and a brochure in the Travel Desk or "Print or download" (227 × 331 to 387 × 289) | Words at the top, the button at the bottom, the picture between them if there's room |
| **Slim** | The album as a list, one list item (1198 × 90, 846 × 90, 576 × 122; added 30 Dec 2026) | Drawn like the list's rows (the user's go-ahead, 30 Dec 2026): their slim ticket, a thin edge of the advert's colour round it; the picture in a stub on the left behind a dashed line (a row of stamps or three photos about twice as wide), whose advert it is, the hook and a line of info, the numbers side by side, the button in a stub punched top and bottom. Where the words don't fit, the same parts go as a Strip's (whose advert it is, the numbers, the line of info), then the picture. On a computer (1198 × 90) the gift advert shows everything; on a tablet held upright (576 × 122) the stamp, hook, info and button (`gift-advert/ad-photo-album-<device>-list.png`) |

How a box is filled (built for the ticket adverts, 29 Dec 2026: `HouseTicketFill`, `utils/plans/houseFit.js`; the box's shape picks a column, row or strip layout, which match Square, Upright and Card, Wide, and Strip):
- **The place tells the advert which shape it's in,** so no advert sets its own height.
- **The words and the button keep their set size.** The picture grows or shrinks to fill the room that's left, always whole and never cropped, so there are no gaps.
- **If the picture would come out smaller than a stamp,** it's left out rather than drawn tiny.
- **An advert never scrolls inside its box** (the user, 29 Dec 2026: "adverts should not scroll").
- **On a phone on its side every box takes a Strip advert that fits on the screen** (the user, 29 Dec 2026: "these 2 need to be the edge cases i mentioned earlier where we just make an advert big enough to fit on screen", of the two galleries). In the galleries the box is the full row and as tall as the part of the panel or page you can see (`ad-country-panel-phone-sideways-gallery.png`, `ad-trip-page-phone-sideways-gallery.png`). It replaces the first idea, the phone's upright advert taller than the screen with people scrolling past it.

## 5. More places: ideas, not agreed yet (29 Dec 2026)

Claude's ideas when the user asked "any other advert placements we can think of?". Each is marked with the user's answer; an agreed one gets its boxes measured and pictured as above. All answered: the plan is complete (29 Dec 2026).

1. **Agreed for the Travel Desk and "Print or download"** (the user, 29 Dec 2026; now in section 1); **no** for the guides' cards. The same day the user had the Travel Desk and the guides' banner hidden until partners join, so only "Print or download" can show ours before then. **The partners' places, filled with our own adverts until partners join:** the country guides' cards, the Travel Desk and "Print or download", empty today. Each has an advert that fits it: a guide the shop's poster of its country, "Print or download" the framed poster or canvas of the map.
2. **The passport book:** an advert page when turning its pages, every so many pages, as the slideshow has. **No** (the user, 29 Dec 2026: "no adverts in the passport book").
3. **The year in travel** ("Your 2026 in travel is ready"): an advert at its end, as the slideshow's end advert, such as the year printed as a poster. **Agreed** (the user, 29 Dec 2026: "i agree with 3"): now in sections 1 and 3 (`ad-year-in-travel-<device>-slide.png`).
4. **The album's folders view:** an advert card among the folder cards, as in the album's photos. **Agreed** (the user, 29 Dec 2026, picking two rows on a phone): now in sections 1 and 3 (`ad-photo-album-<device>-country-cards.png`).
5. **The map's notices** (the cards at the top left, "1 of 2"): one of ours among them on a free map. Always on screen over the map, so the pushiest of these. **No** (the user, 29 Dec 2026: "no at all 3", for 5, 6 and 7).
6. **The emails** ("On this day" and the rest) to someone on the free plan: one of ours at the foot. **No** (the same).
7. **Straight after something's done:** after a postcard is sent online, the printed one; after photos of a country are added, its poster. A one-off card, but it interrupts. **No** (the same).
