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
| **The photo viewer** | The window a photo opens in from a gallery, with Previous and Next under it (decided 29 Dec 2026) | At the same spots as its gallery: flicking past the 12th photo, the 24th… | No |
| **Full screen** | A tap on the photo in the viewer: the photo on black, filling the screen (decided 29 Dec 2026) | As the viewer | No |
| **The slideshow** | Full screen | Two in each show (the user, 29 Dec 2026: "simplify"): one halfway, up for a photo's time, and one at the end, its own slide just before the end card, up for twice a photo's time. The end card itself has no advert: "the end card and the advert shouldnt be the same thing" | Only one, on the end card (to go) |
| **The country guides' cards, the Travel Desk, "Print or download"** | Partners' places only | — | Empty until partners join |

**What fills a slot:** a partner's offer that fits it comes first, and an advertiser who has booked the slot comes before that. Otherwise it gets one of our own adverts, so no slot is ever empty (the user's rule, 29 Dec 2026). A partner's card says "Ad"; ours are marked as ours, never "Ad".

## 2. Who sees them

| Who's looking | What they see |
| --- | --- |
| **The map's owner, on the free plan (Economy)** | The shop's products (poster, framed poster, canvas, mug, postcard) and gifts half the time. Otherwise the plans (the founding members' price while places are left, else Business; First Class), the games (the daily landmark, Vs mode, challenges), or a part of their map they haven't opened yet |
| **Someone signed in, on another person's free map** (or a Business owner's, if they don't pay) | The plans, the deals (paying yearly, a gift) and things to try on their own map, a third each |
| **Someone signed out, on a share link** | The plans, the deals (paying yearly, the free trial, a gift) and what the site does, a third each. Anything that needs an account opens the sign-up page |
| **Anyone who pays** (Business or First Class) | Nothing: no advert slots at all. So nobody on Business is ever shown Business's advert (the user's rule, 29 Dec 2026) |

- **By map:** Economy maps show adverts to everyone viewing them. A Business owner's map shows them only to viewers who don't pay, every 24 photos. First Class maps never show any.
- **The partners' places:** the country guides' cards are for everyone, the Travel Desk for everyone on every plan, and "Print or download" for whoever opens it (a map's editors).

## 3. Sizes

**The place sets the box, and every advert fills it exactly**, whatever kind it is. So any advert can go in any slot ([ADVERT-DESIGNS.md](ADVERT-DESIGNS.md), the first rule).

These were measured on 29 Dec 2026 on five screens, in screen pixels. The pictures, a big labelled box in each place, are in `WorkTop/Design Files/MyPlanetView/Advert Images/`, named `ad-<panel open>-<device>-<position>.png`: the panel `country-panel`, `trip-page`, `photo-viewer`, `full-screen-photo` or `slideshow`; the device `desktop`, `tablet`, `tablet-sideways`, `phone` or `phone-sideways`; the position `gallery`, `photo-area`, `whole-screen` or `slide` (e.g. `ad-trip-page-desktop-gallery.png`).

| Place | Computer (1440 × 900) | Tablet (810 × 1080) | Tablet on its side (1080 × 810) | Phone (Pixel 7, 412 × 839) | Phone on its side (863 × 360) |
| --- | --- | --- | --- | --- | --- |
| **A country's photos** | 659 × 439 | 336 × 336 | 606 × 404 | 370 × 370 | 717 × 717 |
| **A trip's photos** | 511 × 681 | 510 × 680 | 475 × 633 | 330 × 440 | 733 × 733 |
| **The photo viewer** | 1374 × 766 | 744 × 946 | 1014 × 676 | 378 × 753 | 829 × 282 |
| **Full screen** | 1440 × 900 | 810 × 1080 | 1080 × 810 | 412 × 839 | 863 × 360 |
| **The slideshow** | 1100 × 682 | 726 × 857 | 996 × 587 | 408 × 652 | 859 × 293 |

Tablets use the computer's layout (the site's phone layout is for screens under 768 wide or under 500 tall), so their galleries follow the computer's rules. A phone on its side uses the phone's.

How each is worked out:

| Place | Computer and tablet | Phone |
| --- | --- | --- |
| **A country's photos** | The full row, at most two rows of photos tall; three on a tablet held upright, where the panel is narrow (three photos to a row, 336 across) | The full row, as many rows as come nearest half the screen (three on a Pixel 7). On its side, the same three rows: taller than the screen, and people scroll past it |
| **A trip's photos** | Half the row (three of six photos), four rows tall, with photos beside it; on a tablet held upright three of its four photos, also four rows tall | One row more than a country's |
| **The photo viewer** | The screen's width less 66 (at most 1,600) by its height less 134 | The viewer is the whole screen, nothing behind it showing (the user, 29 Dec 2026): width less 34 by height less 86; on its side, height less 78 |
| **Full screen** | The whole screen. The photo's title and close button sit over its top, back and forward over its bottom corners | The same |
| **The slideshow** | The slide's area inside the player, at most 1,100 wide | The player is the whole screen and a photo fills its slide with no padding round it; on its side the bars above and below are half height (the user, 29 Dec 2026) |

**An advert never covers the whole gallery** (the user, 29 Dec 2026: "i dont like the ads blocking out the entire gallery"). Three rows filled a country's panel on a 1440 × 900 screen and a phone's whole screen, so a gallery's advert is at most two rows tall on a computer and about half the screen on a phone, always ending where a row of photos ends.

**The trip page's half row** (the user's idea, 29 Dec 2026): the advert takes the left half of the row and photos fill the right half beside it (`ad-trip-page-desktop-gallery.png`). Tried with the cream Business advert as it's drawn now (`ad-trip-page-desktop-gallery-business-cream-test.png`): at 511 wide it comes out about 760 tall, four and a half rows, and its eight photos shrink to tiny. Four rows (511 × 680) take it with nothing left out once its spacing is tightened (smaller gaps and margins, slightly smaller numbers: about 90 saved), though its photos stay small in one row; or, without its strip of numbers (about 170), with room for bigger photos. To fit three rows (511 × 511) it would also lose its photos and some padding. **Four rows, then** (the user's OK, 29 Dec 2026: "yes thats a good size. the advert doesnt fill the view"). If fewer photos follow the advert than fill the space beside it, that space is left empty (the user, 29 Dec 2026). On a tablet held upright the row holds four photos, so the advert takes three of them, four rows tall: 510 × 680, the computer's box, so one advert layout serves both (the user, 29 Dec 2026: "this can be one col wider", then "make it 4 rows"; `ad-trip-page-tablet-gallery.png`).

What the numbers show:
- **Phones:** the galleries' box is a square of about 330 to 370 (a trip's a row taller). The viewer, full screen and the slideshow are nearly the whole screen: 378 to 412 wide and 652 to 839 tall.
- **Computers and tablets on their side:** the boxes run from a tall half row (475 × 633, 511 × 681) through a wide strip (606 × 404, 659 × 439) to the big wide screens (1014 × 676 up to 1440 × 900).
- **A tablet held upright:** a country's gallery is a square (336 × 336), everything else is tall.

## 4. The shapes

Every box above is one of four shapes, so every advert has four layouts:

| Shape | Where | Layout |
| --- | --- | --- |
| **Square** | The galleries on a phone (about 370 × 370 for a country's; a trip's is a row taller, 330 × 440) and a country's on a tablet held upright (336 × 336) | Words and button first, the picture in the room left beside or under them. The smallest box, so it carries the fewest words |
| **Upright** | The viewer, full screen and the slideshow on a phone or a tablet held upright, and a trip's gallery on a computer or a tablet (511 × 681, 475 × 633, 510 × 680) | Words at the top, the picture in the middle taking whatever room is left, the button at the bottom |
| **Wide** | A country's gallery on a computer or a tablet on its side (659 × 439, 606 × 404), and the viewer, full screen and the slideshow on a computer or a tablet on its side | Words and button on the left, the picture on the right at the box's full height |
| **Strip** | The viewer and the slideshow on a phone on its side (829 × 282, 859 × 293) | A very small advert of its own, made just for these two boxes (the user, 29 Dec 2026): still to be designed |

How a box is filled:
- **The place tells the advert which shape it's in,** so no advert sets its own height.
- **The words and the button keep their set size.** The picture grows or shrinks to fill the room that's left, always whole and never cropped, so there are no gaps.
- **If the picture would come out smaller than a stamp,** it's left out rather than drawn tiny.
- **An advert never scrolls inside its box** (the user, 29 Dec 2026: "adverts should not scroll").
- **In the galleries a phone on its side has no layout of its own** (the user, 29 Dec 2026: "people will just have to scroll alot over a advert cos it is going to be hard to fit"). The advert keeps the phone's upright design and every word, comes out taller than the screen, and people scroll the page past it. Its viewer and slideshow get the Strip adverts instead.
