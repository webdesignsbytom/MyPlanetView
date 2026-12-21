// The passport's cover colours (26 Nov 2026, the user's wish: "add choosing passport colour, just
// the cover colour, and gold or silver lettering stays tied to the plan"; docs/API.md
// "Passport"). The leather only: real passports' colours, and pink (19 Dec 2026, the user's wish:
// "add a pink passport option"), and purple (21 Dec 2026, the user's wish: "need 1 more colour for
// passports"). The client's copy is client/src/utils/passport/passportBook.js COVER_COLOURS (a
// test compares them).
export const PASSPORT_COLOURS = Object.freeze(['BURGUNDY', 'NAVY', 'BLACK', 'GREEN', 'BLUE', 'TAN', 'PINK', 'PURPLE']);

/** One of the cover colours, or null (the plan's own). */
export const isPassportColour = (value) => value === null || PASSPORT_COLOURS.includes(value);

// Its lettering, the foil stamped on the cover (27 Nov 2026, the user's wish: "we need an option
// for silver or gold lettering"), and bronze (21 Dec 2026, the user's wish: "i need bronze
// lettering option"). The client's copy is passportBook.js COVER_LETTERINGS
export const PASSPORT_LETTERINGS = Object.freeze(['GOLD', 'SILVER', 'BRONZE']);

/** Gold, silver or bronze lettering, or null (the plan's own: Business silver, the others gold). */
export const isPassportLettering = (value) => value === null || PASSPORT_LETTERINGS.includes(value);
