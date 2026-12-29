# Our own adverts: the design plan

A draft for your OK (29 Dec 2026). No more adverts or advert places get built until it's agreed. The questions for you are in section 9. Who sees which advert is in `docs/business/ADS-AND-AFFILIATES.md` section 1 and stays as it is.

## 1. The first rule

**Every advert fits every box it can appear in, at every screen size:** nothing cut off, nothing spilling out, no empty gaps, and every advert the same size as any other in the same place. So any advert can go in any slot.

Then, in every box:
- The words and the button are the easiest things to see.
- Each advert has a hook, real information and a button.
- The words are the same on every screen (the one exception is in section 4).

## 2. Where adverts appear

All sizes are in screen pixels.

| Place | What it is | The box | Built today? |
| --- | --- | --- | --- |
| **The gallery grid** | A strip across the whole row, after every 12 photos (24 on a Business owner's map, for viewers who don't pay). In a country's panel and on a trip page | Country panel on a computer: 660 wide. Trip page on a computer: wider, six photos to a row. Phone: the screen's width (320 to 500) | Yes, but with no set height: each advert grows to its own content |
| **The photo viewer** | The window a photo opens in, with Previous and Next under it, and swiping | The photo area: on a computer, the screen less a margin (1,300 × 634 on a 1366 × 768 laptop, up to 1,600 × 946). On a phone held upright, 262 × 458 to 440 × 760. On a phone on its side, about 786 × 288 | No |
| **The full-screen album** | A tap on the photo: the photo on black filling the screen, back and forward over its bottom corners | The whole screen, with the title over its top and the two buttons over its bottom corners | No |
| **The slideshow** | Full screen. Today one advert on the end card only, never mid-show | The whole screen, less a small margin on a computer | End card only |

## 3. The three shapes

Every box above is one of three shapes, so every design needs three layouts:

| Shape | Where | Layout |
| --- | --- | --- |
| **Upright** | Everything on a phone held upright: the grid strip, both viewers and the slideshow. On a phone the grid's advert is the same box as the viewer's, so one phone layout serves all four places | Words at the top, the picture in the middle taking whatever room is left, the button at the bottom |
| **Strip** | The gallery grid on a computer: wider than tall, a fixed height (question 1) | Words and button on the left, the picture on the right at the strip's full height |
| **Wide screen** | Both viewers and the slideshow on a computer, and on a phone on its side | As the strip, with the words larger and the picture bigger. On a phone on its side the picture is small and sits beside the words |

How a box is filled:
- **The place sets the box; the advert fills it exactly.** The place tells the advert which shape it's in, so no advert sets its own height.
- **The words and button never shrink below their set size.** The picture grows or shrinks to fill the room that's left, always whole and never cropped, so there are no gaps.
- **If the picture would be smaller than a stamp,** it's left out rather than drawn tiny.

## 4. When room runs short

On a phone on its side (under 500 tall) or the smallest phone (320 × 568), not everything fits. Things give way in this order, and only in those boxes:

1. The picture gets smaller, then goes.
2. The tickets' strip of numbers at the bottom goes.
3. The list of points goes.

The hook, the line of information and the button always stay. This is the one exception to "the same words on every screen" (question 4).

## 5. The looks

Each set has its own look, so no two sets look the same. All are built from the site's own parts and pictures.

| Set | Adverts | Look | State |
| --- | --- | --- | --- |
| **Shop** | Poster, framed poster, canvas, mug, postcard | The navy banner ticket with the product's own art | Approved; to be fitted to the three shapes |
| **Plans and deals** | Business, First Class, founding members' price, pay yearly, free trial, gift | The share cards (`/dev/share-cards`): tickets in turn cream, navy and "Admit one" burgundy | Approved; to be fitted to the three shapes |
| **Features** | Passport | A page of the passport book | Drawn; to be fitted |
| | Scrapbook | A scrapbook page (the kraft page already drawn) | Drawn as a test; to be fitted |
| | Daily landmark game | The daily game's own look | To draw |
| | Vs mode ("Who's been to more countries?") | Its page's own look | To draw |
| | Challenges ("Challenge your friends to anything") | Its page's own look | To draw |
| | Bucket list | Its page's own look | To draw |
| | Trips | The trip page's ticket | To draw |
| | Bringing your Polarsteps trips over | Its page's own look | To draw |
| | Make your own map (people viewing a shared map) | The map itself | To draw |

Each feature advert is drawn the way the feature looks on its own page. I look at that page before drawing, and show you one before going on to the next.

## 6. Mixing in, and how it behaves

- **The grid:** as today, every 12 photos (24 on a Business owner's map).
- **Both viewers:** the advert comes up when someone flicks past the same spots as in the grid (after the 12th photo, the 24th…), so flicking through matches the grid. Next, back, a swipe and the arrow keys pass it like a photo. Photo counts and numbers skip it, and nothing about it can be edited or downloaded (question 2).
- **The slideshow:** mixed in at the same spots and held for twice a photo's time, as it has more to read. Pause, back and forward work as on a photo. The end card keeps its advert too (question 3).
- **Who sees what:** unchanged. Nobody who pays sees an advert slot.

## 7. Rules every design follows

- The site's own parts and pictures only; nothing downloaded or made up.
- The main button is the site's burgundy button with the plane arrow (`PlaneArrow`); choices are the blue buttons.
- Photo frames are white or none; never a gold or yellow ring on a photo.
- No red or burgundy lines, borders or outlines.
- No white corners or edges: each advert draws its own ground to its edges.
- It looks the same on light and dark pages (the trip page has both): each advert brings its own ground.
- No movement with reduced motion on. It works with an ad blocker. Analytics hears only which card was shown or chosen.
- One link with a clear name; reachable by keyboard in the viewers and slideshow, and announced there like a slide.

## 8. How each design is checked, and the order of work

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
1. You agree this plan and answer section 9.
2. I build the shared frame that takes the three shapes, plus the advert in both viewers and mixed into the slideshow, all with one advert: the passport page. You get pictures of it in every box.
3. I fit the approved shop, plans and deals adverts to the frame, and show them.
4. I draw the other eight feature adverts one at a time, showing each before the next.
5. Then the tests, the docs (`docs/API.md`, ADS-AND-AFFILIATES, CODEBASE-NOTES) and the credits for the 12 small travel photos the Business and First Class adverts use.

## 9. Questions for you

1. **How tall is the strip in the grid on a computer?** My pick is **three rows of photos** (about 660 in a country's panel): every advert keeps all its words and has room for its picture. Two rows (about 440) takes less of the gallery, but the tickets lose their strip of numbers and their points sit side by side.
2. **Should adverts show in both photo viewers when flicking with Next,** at the same spots as in the grid?
3. **Should adverts be mixed into the slideshow** every 12 photos, held for twice a photo's time? That changes the rule that it shows one only on the end card.
4. **In the smallest boxes** (a phone on its side, the smallest phone), may the points give way so that the hook, the information and the button always fit?
5. **Still open from before:** should Business members see First Class adverts? Today nobody who pays sees an advert slot at all.
