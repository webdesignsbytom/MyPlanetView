# Pictures of the site, for the site

Some places on the site show a picture of the site itself. Until the site is finished, each uses a stand-in. Once it's finished, take these from the demo map ([PROMO-MATERIAL.md](../launch/PROMO-MATERIAL.md) section 2), in the same session as the promo screenshots, so every picture shows the same map.

**Rules for every picture**
- Only the demo map's own photos. Never the test account Maya's: her photos are from Wikimedia Commons, and most of their licences need the photographer's name beside them.
- No dev server tabs or browser bars in the picture.
- Light mode, unless the picture is for a dark place.
- Hand them over as PNGs in one folder. Claude crops them to shape and makes the AVIF and WebP copies the site uses.

## Needed: the site shows a stand-in now

### 1. The founding members' card

**Where it shows:** in the ad slots of photo galleries (a country's album, a trip's photos) and at a slideshow's end, wherever no travel offer fills the slot, while founding places are left, taking turns with the other cards (1b). Anyone who doesn't pay may see it: the map's owner on the free plan, and the people a free map is shared with. It opens the Pricing page.

**Shape:** square. It's drawn small, about 100 to 200 pixels across, with a strip of words over its bottom fifth ("Business £4.49 a month", "112 of 250 places left") and a "Founding" stamp in its top left corner. So the picture needs one clear subject in its middle and top, readable at thumbnail size.

**Size to take:** at least 960 × 960.

**What it could show:** the passport open on a page of stamps, or Business's navy cover on its own. Either says "what you'd be paying for" at a glance.

**Stand-in now:** the FAQ's passport screenshot, cropped square.

**Files:**
- `client/src/assets/houseCards/founding-temp-480.avif`
- `client/src/assets/houseCards/founding-temp-480.webp`

Claude replaces them and sets `temporary` to false in `FOUNDING_CARD_PICTURE` (`client/src/utils/plans/houseCards.js`).

### 1b. Our other gallery cards (26 Dec 2026; more on 29 Dec 2026)

**Where they show:** every ad slot no travel offer fills, taking turns with the founding card (`client/src/utils/plans/houseCards.js`). The map's owner on the free plan gets the shop's products half the time; the people a map is shared with get the plans, deals and features.

**Shape:** the same as the founding card's: square, drawn about 100 to 200 pixels across, a stamp in the top left corner and a strip of words over the bottom fifth. At least 960 × 960, one clear subject in the middle and top.

**What each could show, and its stand-in now** (each stand-in is a screenshot of its page in development mode, cropped square; the shop's are the shop page's own pictures of each product wearing its sample, the plans' and deals' the Pricing page's tickets with their prices hidden, `ownMap` the shop's sample map):

| Card | Opens | Could show |
| --- | --- | --- |
| `business` | Pricing | A country's album full of photos |
| `firstClass` | Pricing | A trip's video playing on the map |
| `yearly` | Pricing | A calendar with four months crossed off as free |
| `trial` | Pricing | A boarding pass marked "free" |
| `ownMap` | Sign-up | A world map with its countries filled in and photos on them |
| `shopPoster` | The shop's poster | A poster of a travel photo on a wall |
| `shopFramed` | The shop's framed poster | A framed travel photo on a wall |
| `shopCanvas` | The shop's canvas | A canvas of a travel photo above a sofa |
| `shopMug` | The shop's mug | A mug with a travel photo, on a table |
| `shopPostcard` | The shop's postcard | A postcard of a travel photo, written on |
| `gift` | Gifts | A gift card with a ribbon |
| `dailyGame` | The daily landmark game | A landmark half hidden, a question mark |
| `compare` | Vs mode | Two maps side by side |
| `challenges` | Challenges | Friends with a trophy |
| `passport` | The map's passport | The passport open on its stamps |
| `bucketList` | The map's bucket list | A ticked list beside a view |
| `scrapbook` | The map's scrapbook | A scrapbook page of landmark photos |
| `trips` | The map's trips | A trip's tickets and a planned route |
| `import` | Bringing trips from Polarsteps | Trip photos moving onto the world map |

**Files:** `client/src/assets/houseCards/<card>-temp-480.avif` and `.webp`. Claude replaces them and sets each card's `temporary` to false (`stand()` in `houseCards.js`).

## Already pictures of the site: retake once it's finished

These are screenshots of the site in development mode. They work, but should show the finished site and the demo map.

### 2. The FAQ's four prints

**Where they show:** the top of the FAQ page, four tilted prints.

**Pictures:**
1. the whole world as the map page opens;
2. the United States on its own country map;
3. the passport open at France;
4. Settings open at Plan (`plan`, in place of Europe on the world map since 25 Dec 2026, the user's choice). It's the showcase account's shot cut to the panel, and its invite link shows a `localhost` address: retake it on the finished site.

**Size to take:** 1280 × 640 each, menus put away.

**Made by:** `node images/src/tools/faq-pictures.mjs "<folder of the four PNGs>"`, from the repo root.

### 3. The map style pictures in Settings

**Where they show:** Settings, Map style: a strip of each style.

**Picture:** the whole world map in the Regular type and the default style (`map-styles/regular-949`), and each other style's picture if its look has changed since it was made.

**Made by:** `images/`'s `gen-images.mjs`, then `node images/src/tools/style-previews.mjs` for the strips.
