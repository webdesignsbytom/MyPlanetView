# The print shop: a plan (Printful)

Written 29 Nov 2026 at the user's request. Not built yet. Printful's features and prices are as of mid-2026: check them in its API documentation when building.

## The idea

People order real things with their own pictures on them, printed and posted by Printful:
- their map as a poster;
- a photo from their map on a mug, a canvas or a jigsaw;
- a postcard they made.

Nothing is bought ahead and there's no monthly fee. We set the price, the customer pays us, and Printful charges us its price and the postage. The difference is ours.

Printful's usual store sells fixed designs, but its API takes a print file with each order, so every customer's picture can be different.

## Why it fits

- **The site already draws the pictures:**
  - the map poster, at 300 dpi, A4 to 70 × 50 cm or a size of your own;
  - the postcards, the share cards and the year card.
- **Keepsakes are the pitch:** a whole life's map, not just trip recording.
- **It sells the paid plans:** Economy keeps a 2,400 px print copy of each photo, fine up to about A4 or a mug, while Business and First Class keep the originals. So big photo prints and canvases want a paid map.

## What the customer sees

1. **"Make something":** in the poster dialog, beside "Print or download" on a country and a trip, and in the photo viewer.
2. **Choose a product,** then its size or colour.
3. **Choose the picture:**
   - the map's poster (its look and title, as in the poster dialog);
   - a photo, cropped to the product's shape;
   - a postcard they made.
4. **A preview** of the picture on the product, from Printful's mockup generator.
5. **Pay:** Stripe Checkout, as gifts are paid for now, which also asks for the delivery address.
6. **Emails:** "Order confirmed", then "On its way" with the tracking link. The account page lists "Your orders".

## Products to start with

| Product | Picture | Note |
| --- | --- | --- |
| Poster (matte paper) | The map poster | Every plan: the poster is drawn at 300 dpi for its size |
| Framed poster | The map poster | The best seller on most poster shops |
| Mug | The map, or a photo | A 2,400 px Economy copy is enough |
| Canvas | The map, or a photo | Photos bigger than A4 want an original, so a paid map |
| Jigsaw puzzle | The map, or a photo | A family gift |
| Later | | Fridge magnets, totes, cards and postcards: check Printful's catalogue for each |

Photo books and a child's travel book need a book printer. Printful has none, but Gelato does photo books (phase 4).

## Money

- **The price** is Printful's cost, plus the postage, plus our cut, minus Stripe's fee (about 1.5% + 20p on a UK card).
- **An example, with made-up round numbers:** Printful charges £9 for the mug and £5 for UK postage, and we sell it for £22 with postage included. That leaves about £7.50.
- **Postage:** flat rates for each zone (the UK, Europe, the rest of the world), offered as Checkout's shipping choices and set a little above Printful's. We deliver only to the countries in those zones.
- **We never pay first:** Printful charges our card, or the balance kept in Printful's wallet, only when the order is sent to it, which is after the customer has paid us.
- **Refunds:** made by hand in Stripe. An order is cancelled at Printful if it hasn't gone into production.

## How it works in the code

### The client

- **The maker:** `components/printShop/` (a lazy dialog): products, options, picture, preview, price and "Order".
- **The print file:**
  - drawn in the browser at the product's print-file size (from Printful's catalogue), as the poster is (`drawMapPoster`);
  - a photo is cropped the way the passport photo is;
  - it's uploaded to the private bucket by presign (resource `printFile`, `myplanetview/prints/<userId>/<random>.png`), as postcards' own pictures are.
- **Too small to print well:** a picture under 150 dpi for the product gets a warning, and a smaller product suggested. For a photo, that's a paid map's original.
- **Also:** `api/printShopApi.js`; the account page's "Your orders"; the Pricing page's line on print sizes.

### The server

- **The products** are our own short list in `utils/constants/printProducts.js` (the client's copy compared by a test):
  - Printful's product and variant ids;
  - our price per variant and per postage zone;
  - the print file's size, and the smallest picture that prints well;
  - which pictures a product takes.
- **Printful's API** is wrapped in `services/print/printful.js` (catalogue checks, mockups, files, orders, cancelling), loaded on first use, as Stripe is. The integration tests replace it with an in-memory Printful, as they do Stream.
- **A `PrintOrder` table:**
  - who, the product and variant, the print file (a `MediaItem`);
  - our price, and Printful's cost and postage;
  - the Stripe Checkout id and Printful's order id;
  - the status (`DRAFT`, `PAID`, `SENT`, `SHIPPED`, `FAILED`, `CANCELLED`, `REFUNDED`), the tracking link and the dates.

  It needs a migration.
- **The routes,** `/api/print-orders`:
  - a mockup, rate limited and cached per print file and variant, as Printful limits its mockup generator;
  - Checkout: verified email, one-off, the delivery address asked for, only ids in Stripe's metadata;
  - your own orders;
  - the admin's list, with "Send again".
- **After payment:** the Stripe webhook's `checkout.session.completed`, beside the gifts' handling:
  - marks the order paid and sends it to Printful, with our order id as Printful's `external_id`, so a retry never orders twice;
  - if Printful can't be reached, the order stays `PAID` for the daily job to send again;
  - after a few failures the admins get an email, as a failed daily job does now.
- **Printful's webhooks** (shipped, failed, on hold, returned) arrive at `/api/print-orders/printful-webhook`, checked with a secret, and update the order. "Shipped" emails the customer the tracking link (`users/printShippedEmail.handlebars`).
- **The daily job:**
  - sends again any paid order that didn't reach Printful;
  - deletes a delivered order's print file once the claims window has passed (60 days).
- **"Your data"** lists the orders. The admin page is `/admin/print-orders`.

### Mock mode

`dev/mock/handlers/printShop.js`: the products; a "mockup" that's the print file on a plain background; Checkout paid at once; the order shipped a few seconds later.

## Rules and words to write

- **The terms:**
  - things made to order have no 14-day change of mind (the UK's Consumer Contracts Regulations leave personalised goods out);
  - a misprint or damage is reprinted or refunded, within Printful's claims window (about 30 days: check);
  - you must have the rights to the picture you print;
  - we can refuse a picture that breaks Printful's content rules.
- **The privacy policy:** the picture and the delivery address go to Printful to make and post the order, and are kept until it's delivered and the claims window has passed.
- **VAT:** printed goods follow different rules from the subscriptions ([documents/VAT.md](../documents/VAT.md), question 8).
- **Only the customer's own pictures, and our own art:**
  - never the landmark photos from Wikimedia Commons, whose licences ask for credit and share-alike;
  - the country posters only once their rights are checked (the launch checklist).

## What you do first

1. **A Printful API store:** in Printful, add a store of the "Manual order platform / API" kind, then make a private API token for it. Claude adds `PRINTFUL_API_TOKEN`, `PRINTFUL_STORE_ID` and `PRINTFUL_WEBHOOK_SECRET` to `server/.env.example`, and you set them in the env files.
2. **Billing:** add a card in Printful, or top up its wallet.
3. **Samples:** order samples of the first products to see the quality. Printful has sample discounts.
4. **Prices and countries:** choose the prices and the countries to deliver to.
5. **The accountant:** ask question 8 of the VAT doc.

## Phases

1. **The map as a poster and a framed poster.** Its file is already made. This phase builds the maker, the preview, Checkout, the order to Printful and the tracking email.
2. **Photos on mugs, canvases and jigsaws.** Also "Your orders" and the admin page.
3. **More products:** magnets, totes, cards, and postcards printed from the postcard maker.
   - The logo shop's own designs: either here, or as a normal Printful store of its own with no code.
4. **Photo books and a child's travel book,** through Gelato or a book printer.

## Tests

As every change gets:
- **client unit tests:** the product list compared with the server's, the picture-size warning, the maker's steps;
- **server unit tests:** prices, postage zones, the order sent to Printful;
- **integration tests:** a fake Printful and Stripe, with real webhook signatures; paid means ordered exactly once; retries; Printful's webhooks; a refund;
- **mock-mode e2e tests:** choose, preview, pay, then "Your orders".

## To decide

- **Which products first?** Suggested: poster, framed poster and mug.
- **Prices and cut.** Is UK postage included in the price?
- **Which countries** to deliver to?
- **Printful alone, or Gelato too?** Gelato prints in more countries, so postage abroad is cheaper, and it does photo books.
- **Can Economy members order?** Suggested yes: anyone can, and paid maps make bigger photo prints.
