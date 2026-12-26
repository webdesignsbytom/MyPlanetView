// The print shop's products (docs/API.md "The print shop", HISTORY.md job 20; 11 Dec 2026, the
// user's choice: posters, framed posters, canvases, mugs and postcards, each printed with the
// customer's own picture and posted by Printful). Each product is one of Printful's catalogue
// products; each variant one of its catalogue variants (`id`, never changed: an order keeps
// it), with its size as people read it and its physical size, upright.
//
// `printFile` is the picture Printful prints, in pixels at 300 dpi, upright: used until
// Printful's own print file sizes have been read (services/shop/catalogue.js, with the token),
// and by mock mode. `fallbackCostPence` is Printful's US$ price of 11 Dec 2026 × 0.8, shown
// only until its own GBP price has been read; what a buyer pays always comes from Printful's
// quote for their order (utils/shop.js quoteFromCosts).
//
// `turns`: the picture may be landscape on a product printed upright (rotated into the print
// file); a mug's never turns. `layouts`: a mug's picture round the whole mug, or once on each
// side. `frames`: a framed poster's frame colours, each variant naming its own.
// `picture`: the product picture the browser draws the customer's picture on (client
// utils/shop/shopPictures.js, made by images/src/tools/shop-pictures.mjs).
// The client keeps a copy (client/src/utils/shop/shopProducts.js; a test compares them).

const cm = (inches) => Math.round(inches * 2.54 * 100) / 100;
const px = (centimetres) => Math.round((centimetres / 2.54) * 300);
const usd = (dollars) => Math.round(dollars * 80);

// A variant measured in centimetres, upright
const sized = (id, size, widthCm, heightCm, dollars, extra = {}) =>
  Object.freeze({ id, size, widthCm, heightCm, printFile: Object.freeze({ width: px(widthCm), height: px(heightCm) }), fallbackCostPence: usd(dollars), ...extra });

// One measured in inches
const inches = (id, size, width, height, dollars, extra = {}) => sized(id, size, cm(width), cm(height), dollars, extra);

// A print file bigger than its variant (Printful's own sizes, read 11 Dec 2026, upright): a
// canvas's holds the picture's wrap round the sides, a postcard's a trim edge. The variant's
// size sits in its middle (the client's shopRules.js withFace), the rest the picture's edges
// mirrored. The product says which (`edge`).
const edged = (width, height) => ({ printFile: Object.freeze({ width, height }) });

const FRAMED = [
  // [size, widthCm, heightCm, [black id, $], [white id, $], [oak id, $]]
  ['21 × 30 cm', 21, 30, [9356, 21.95], [10296, 21.95], [11790, 23.5]],
  ['30 × 40 cm', 30, 40, [9357, 31.25], [10297, 31.25], [11791, 34.25]],
  ['A2 (42 × 59.4 cm)', 42, 59.4, [19643, 46.95], [19648, 46.95], [19653, 46.95]],
  ['50 × 70 cm', 50, 70, [9358, 58.75], [10298, 58.75], [11792, 63.5]],
  ['A1 (59.4 × 84.1 cm)', 59.4, 84.1, [19642, 75.95], [19647, 74.75], [19652, 76.25]],
];

export const SHOP_FRAMES = Object.freeze(['black', 'white', 'oak']);

export const MUG_LAYOUTS = Object.freeze(['wrap', 'twice']);

export const SHOP_PRODUCTS = Object.freeze([
  Object.freeze({
    key: 'poster',
    name: 'Poster',
    printfulProductId: 268,
    turns: true,
    picture: 'poster',
    variants: Object.freeze([
      sized(8947, '21 × 30 cm', 21, 30, 7.5),
      sized(8948, '30 × 40 cm', 30, 40, 10.25),
      sized(19516, 'A2 (42 × 59.4 cm)', 42, 59.4, 12.95),
      sized(8952, '50 × 70 cm', 50, 70, 12.95),
      sized(19515, 'A1 (59.4 × 84.1 cm)', 59.4, 84.1, 17.95),
      sized(8954, '70 × 100 cm', 70, 100, 18.25),
    ]),
  }),
  Object.freeze({
    key: 'framed-poster',
    name: 'Framed poster',
    printfulProductId: 304,
    turns: true,
    picture: 'framed',
    frames: SHOP_FRAMES,
    variants: Object.freeze(
      FRAMED.flatMap(([size, widthCm, heightCm, ...frames]) =>
        frames.map(([id, dollars], index) => sized(id, size, widthCm, heightCm, dollars, { frame: SHOP_FRAMES[index] })),
      ),
    ),
  }),
  Object.freeze({
    key: 'canvas',
    name: 'Canvas',
    printfulProductId: 3,
    turns: true,
    picture: 'canvas',
    edge: 'wrap',
    variants: Object.freeze([
      inches(19293, '8″ × 10″', 8, 10, 16.25, edged(3300, 3900)),
      inches(823, '12″ × 12″', 12, 12, 22.75, edged(5400, 5400)),
      inches(5, '12″ × 16″', 12, 16, 24.25, edged(5400, 6600)),
      inches(824, '16″ × 16″', 16, 16, 28.95, edged(6600, 6600)),
      inches(6, '16″ × 20″', 16, 20, 29.5, edged(6600, 7800)),
      inches(7, '18″ × 24″', 18, 24, 34.75, edged(7200, 9000)),
      inches(825, '24″ × 36″', 24, 36, 53.5, edged(9000, 12600)),
    ]),
  }),
  Object.freeze({
    key: 'mug',
    name: 'Mug',
    printfulProductId: 19,
    turns: false,
    picture: 'mug',
    layouts: MUG_LAYOUTS,
    // The print round the mug: wide, so its sizes are the band's, never the mug's
    variants: Object.freeze([inches(1320, '11 oz', 9, 3.5, 6.5), inches(4830, '15 oz', 9, 3.8, 8.75)]),
  }),
  Object.freeze({
    key: 'postcard',
    name: 'Postcard',
    printfulProductId: 433,
    turns: true,
    picture: 'postcard',
    edge: 'trim',
    // Printful's own back (its QR code in the lower left); the picture is the front, 6″ × 4″
    variants: Object.freeze([inches(11513, '4″ × 6″', 6, 4, 1.5, edged(1842, 1240))]),
  }),
]);

export const SHOP_PRODUCT_KEYS = Object.freeze(SHOP_PRODUCTS.map((product) => product.key));

export const shopProductFor = (key) => SHOP_PRODUCTS.find((product) => product.key === key) ?? null;

// A variant of a product, or null
export const shopVariantFor = (product, variantId) => product?.variants.find((variant) => variant.id === variantId) ?? null;

// Every variant id we sell (the catalogue's price and print file reads)
export const SHOP_VARIANT_IDS = Object.freeze(SHOP_PRODUCTS.flatMap((product) => product.variants.map((variant) => variant.id)));
