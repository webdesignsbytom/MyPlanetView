// The scrapbook's books (24 Dec 2026, the user's wish: four books, each a cover design and a page
// design, every page in one book in the same style; docs/API.md "Passport"). A map's scrapbook is
// one book, chosen by the owner or a co-owner on their first visit and seen by everyone who opens
// it. The client's copy is client/src/utils/scrapbook/scrapbookDesigns.js (each design's `value`):
// keep the two in step.
export const SCRAPBOOK_DESIGNS = Object.freeze(['COLLAGE', 'JOURNAL', 'NIGHT', 'KEEPSAKE']);

/** One of the scrapbook's books, or null (not chosen yet). */
export const isScrapbookDesign = (value) => value === null || SCRAPBOOK_DESIGNS.includes(value);
