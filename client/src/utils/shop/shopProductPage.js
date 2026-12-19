// The print shop's product page (19 Dec 2026, the user's wish: "its missing all the good stuff a
// product page needs"): what each product is, its sizes and prices as a table, the shop's
// promises and its questions. Pure; every claim one the shop keeps (docs/API.md "The print
// shop", the terms' "The print shop").
import { CLAIMS_WORDS, FRAME_WORDS } from './shopWords';
import { isAvailable } from './shopRules';

// The shop's pages' width: the bucket list page's cards' (three quarters of its 104rem; 19 Dec
// 2026, the user's wish: "the shop page should be a little wider like the bucketlist page")
export const SHOP_WIDTH = 'max-w-[78rem]';

/** What the shown price is: an item's, for one (the server's displayPricePence), postage apart. */
export const PRICE_NOTE = 'For one. Postage to your address is added, and the full price shows before you pay.';

/** What every order gets, by the price (the page's icons by `key`). */
export const SHOP_PROMISES = Object.freeze([
  Object.freeze({ key: 'made', label: 'Printed when you order' }),
  Object.freeze({ key: 'posted', label: 'Posted almost anywhere' }),
  Object.freeze({ key: 'private', label: 'Your photo stays private' }),
]);

const NUMBER_WORDS = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten'];

/** A product's sizes, each once (a framed poster's sizes are shared by its frames), in order. */
export const sizesOf = (product) => [...new Set((product?.variants ?? []).map((variant) => variant.size))];

/** "Six sizes, from 21 × 30 cm to 70 × 100 cm", or "One size: 4″ × 6″". */
export function sizesWords(product) {
  const sizes = sizesOf(product);
  if (sizes.length === 1) return `One size: ${sizes[0]}.`;
  return `${NUMBER_WORDS[sizes.length] ?? sizes.length} sizes, from ${sizes[0]} to ${sizes[sizes.length - 1]}.`;
}

// Each product's own details, after its sizes (the product list's words: shopWords.js)
const OWN_DETAILS = Object.freeze({
  poster: ['Printed on thick matte paper.', 'Posted rolled in a tube, so it’s never folded.', 'A frame isn’t included: the framed poster comes ready to hang.'],
  'framed-poster': [
    'Printed on matte paper, in a wooden frame with a clear front.',
    'Frames in black, white or oak.',
    'The sizes are the print’s; the frame is a little bigger.',
    'Ready to hang when it arrives.',
  ],
  canvas: [
    'Printed on canvas and stretched round a wooden frame.',
    'Its sides carry a mirrored strip of your photo’s edges, so nothing in the picture is lost round them.',
    'Ready to hang when it arrives.',
  ],
  mug: ['A white glossy mug: 11 oz holds a normal cup of tea, 15 oz a big one.', 'Your photo all the way round, or once on each side so it shows whichever hand holds it.'],
  postcard: ['Your photo on the front of a thick card.', 'Room on the back to write your message.', 'Upright or on its side, whichever suits your photo.'],
});

/** What you get: its sizes, its own details, then how a photo is checked. */
export function productDetails(product) {
  if (!product) return [];
  return [sizesWords(product), ...(OWN_DETAILS[product.key] ?? []), 'Sizes your photo hasn’t the pixels for aren’t offered, and a size that may look a little soft says so.'];
}

/**
 * The sizes and prices table's rows, in the product's order: `{ size, cells }`, each cell
 * `{ variantId, frame, pricePence }` (`pricePence` null while Printful doesn't make it). A
 * framed poster's row has a cell per frame (`frames` its columns); any other one cell.
 * -> `{ frames, rows }`
 */
export function priceRows(product, catalogueProduct) {
  if (!product) return { frames: [], rows: [] };
  const priced = (id) => catalogueProduct?.variants?.find((v) => v.id === id) ?? null;
  const cell = (variant) => {
    const entry = priced(variant.id);
    return { variantId: variant.id, frame: variant.frame ?? null, pricePence: isAvailable(entry) && Number.isFinite(entry?.pricePence) ? entry.pricePence : null };
  };
  const frames = product.frames ? [...product.frames] : [];
  const rows = sizesOf(product).map((size) => {
    const variants = product.variants.filter((v) => v.size === size);
    const cells = frames.length ? frames.map((frame) => variants.find((v) => v.frame === frame)).filter(Boolean).map(cell) : [cell(variants[0])];
    return { size, cells };
  });
  return { frames, rows };
}

/** A frame's column heading */
export const frameHeading = (frame) => FRAME_WORDS[frame] ?? frame;

/** The questions under a product, each answered in full (ids for `faq-shop-<id>`). */
export function shopQuestions(product) {
  const name = (product?.name ?? 'print').toLowerCase();
  return [
    {
      id: 'postage',
      question: 'How much is postage?',
      answer: 'It depends on where it’s going. Fill in the address and you’ll see the printer’s price for posting it there, and the total, before you pay anything.',
    },
    {
      id: 'where',
      question: 'Where can you post it?',
      answer: 'Almost anywhere in the world: our printer posts to most countries. If it can’t reach an address, you’re told before you pay.',
    },
    {
      id: 'present',
      question: `Can I send the ${name} straight to someone as a present?`,
      answer: 'Yes. Tick “It’s a present”, put in their address and add a note if you like. It’s posted straight to them.',
    },
    {
      id: 'photos',
      question: 'Which photos print well?',
      answer:
        'The more pixels a photo has, the bigger it prints sharp. Once you choose one, each size says how it will look: a size it hasn’t the pixels for can’t be chosen, and one that may look a little soft says so.',
    },
    {
      id: 'albums',
      question: 'Can I use the photos on my map?',
      answer: 'Yes. “Choose from your albums” opens your map’s photo album, or you can upload a photo from your device. Your photo isn’t sent anywhere until you ask for the price.',
    },
    {
      id: 'tracking',
      question: 'Can I follow my order?',
      answer: 'Yes. Your orders page shows where each one has got to, with its tracking once it’s posted.',
    },
    {
      id: 'wrong',
      question: 'What if something’s wrong when it arrives?',
      answer: `${CLAIMS_WORDS} Each one is made just for you, so we can’t take one back if you change your mind.`,
    },
  ];
}
