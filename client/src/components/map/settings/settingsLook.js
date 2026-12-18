// Settings' look (18 Dec 2026, the user's design): gold headings in the book serif, as written
// (no capitals), cream words, quieter notes, and dashed gold lines between rows, parts and the
// two columns. In the map's own colours (the atlas card's), so Black and white's greys reach them.

// A part's heading ("Map style", "Places you’ve been") and a heading inside it ("Map type", "The sea")
export const SETTINGS_HEADING = 'text-xl leading-tight text-atlas-gold';
export const SETTINGS_SUBHEADING = 'text-lg leading-tight text-atlas-gold';
// The line under a heading ("Visible to everyone you share this map with.")
export const SETTINGS_NOTE = 'text-sm text-atlas-muted';

// Things one under another with a dashed line between each two, a little room either side of it
// (whole class names, as Tailwind finds them in the source)
export const DASHED_STACK = 'grid content-start gap-5 [&>*+*]:border-t-2 [&>*+*]:border-dashed [&>*+*]:border-poster-brown/50 [&>*+*]:pt-5';
// Rows (a switch's, a colour's) with a thin dashed line between each two
export const DASHED_ROWS = '[&>*+*]:border-t [&>*+*]:border-dashed [&>*+*]:border-poster-brown/50';
// The dashed line down between two columns, or across between them when they're one under another
export const COLUMN_RULE = 'border-t-2 border-dashed border-poster-brown/50 pt-5 lg:border-t-0 lg:border-l-2 lg:pt-0 lg:pl-6';
