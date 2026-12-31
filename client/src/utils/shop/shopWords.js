// The print shop's words (docs/API.md "The print shop"): what each product is, its choices, how
// sharp a picture will print, and where an order has got to.
import { SHOP_PRODUCTS, shopVariantFor } from './shopProducts';
import { MIN_DPI, SHOP_CLAIMS_DAYS } from './shopRules';

export const PRODUCT_WORDS = Object.freeze({
  poster: Object.freeze({
    blurb: 'Your photo on thick matte paper, posted rolled in a tube.',
    sizesNote: 'Sizes in centimetres. A frame isn’t included.',
  }),
  'framed-poster': Object.freeze({
    blurb: 'Your photo on matte paper in a wooden frame, behind a clear front, ready to hang.',
    sizesNote: 'Sizes are the print’s, in centimetres; the frame is a little bigger.',
  }),
  canvas: Object.freeze({
    blurb: 'Your photo stretched round a wooden frame, ready to hang.',
    sizesNote: 'Sizes in inches.',
  }),
  mug: Object.freeze({
    blurb: 'Your photo on a white glossy mug, all the way round or once on each side.',
    sizesNote: 'An 11 oz mug holds a normal cup of tea; a 15 oz one a big one.',
  }),
  postcard: Object.freeze({
    blurb: 'Your photo on the front of a thick postcard, with room to write on the back.',
    sizesNote: 'One card, 4 × 6 inches.',
  }),
});

export const FRAME_WORDS = Object.freeze({ black: 'Black', white: 'White', oak: 'Oak' });

export const LAYOUT_WORDS = Object.freeze({
  wrap: Object.freeze({ label: 'All the way round', hint: 'One wide picture round the mug. A panorama suits it.' }),
  twice: Object.freeze({ label: 'On both sides', hint: 'The picture once on each side, so it shows whichever hand holds it.' }),
});

export const ORIENTATION_WORDS = Object.freeze({ portrait: 'Upright', landscape: 'On its side' });

/** How sharp a picture will print at a size, in words, or '' when it's fine */
export function qualityWords(quality) {
  if (quality === 'soft') return 'Your photo may look a little soft up close at this size.';
  if (quality === 'poor') return 'Your photo has too few pixels for this size.';
  return '';
}

/** A size Printful no longer makes (the server's catalogue: `available: false`) */
export const NOT_AVAILABLE = 'Not available just now.';

/** Why a zoomed-in crop can't be ordered */
export const TOO_ZOOMED = `Zoomed in this far, your photo would print blurry (under ${MIN_DPI} dots an inch). Zoom out, or choose a smaller size.`;

/** The product and size in words (the server's orderItemName) */
export function itemName({ productKey, variantId, layout }) {
  const product = SHOP_PRODUCTS.find((p) => p.key === productKey) ?? null;
  const variant = shopVariantFor(product, variantId);
  if (!product || !variant) return 'A print';
  const parts = [product.name, variant.size];
  if (variant.frame) parts.push(`${variant.frame} frame`);
  if (layout === 'twice') parts.push('picture on both sides');
  if (layout === 'wrap') parts.push('picture all the way round');
  return parts.join(', ');
}

// Where an order has got to, as its buyer reads it
const STATUS_WORDS = Object.freeze({
  DRAFT: Object.freeze({ label: 'Waiting for payment', text: 'We haven’t heard from the payment page yet. This page checks again by itself.' }),
  // Paid by a bank debit, its money still on its way (docs/API.md "Late payments", 31 Dec 2026)
  PENDING: Object.freeze({
    label: 'Payment on its way',
    text: 'Bank payments take a few days to clear. Once yours has, it goes to the printer and we’ll email you.',
  }),
  PAID: Object.freeze({ label: 'Paid', text: 'Paid, and on its way to the printer.' }),
  SENT: Object.freeze({ label: 'Being printed', text: 'With the printer, who’ll post it as soon as it’s made.' }),
  SHIPPED: Object.freeze({ label: 'Posted', text: 'Printed and posted.' }),
  FAILED: Object.freeze({ label: 'Held up', text: 'The printer couldn’t make it. We’ll be in touch, and refund you if it can’t be put right.' }),
  CANCELLED: Object.freeze({ label: 'Cancelled', text: 'Cancelled. We’ll refund you if you haven’t been already.' }),
  REFUNDED: Object.freeze({ label: 'Refunded', text: 'Refunded in full, back to the card you paid with.' }),
});

export const statusWords = (status) => STATUS_WORDS[status] ?? STATUS_WORDS.PAID;

/** A misprint or damage: what the buyer is told to do */
export const CLAIMS_WORDS = `Something wrong with it when it arrives? Send us a message with a photo within ${SHOP_CLAIMS_DAYS} days and we’ll put it right.`;

/** An address on lines, as a label */
export function addressLines(recipient, countryName = (code) => code) {
  if (!recipient) return [];
  const town = [recipient.city, recipient.stateCode, recipient.zip].filter(Boolean).join(' ');
  return [recipient.name, recipient.address1, recipient.address2, town, countryName(recipient.countryCode)].filter(Boolean);
}
