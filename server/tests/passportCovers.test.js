// The passport's cover colours (26 Nov 2026, the user's wish; src/utils/passportCovers.js)
import { describe, expect, it } from 'vitest';
import { PASSPORT_COLOURS, PASSPORT_LETTERINGS, isPassportColour, isPassportLettering } from '../src/utils/passportCovers.js';

describe('isPassportColour', () => {
  it('takes one of the cover colours, or null for the plan’s own', () => {
    for (const colour of PASSPORT_COLOURS) expect(isPassportColour(colour)).toBe(true);
    expect(isPassportColour(null)).toBe(true);
  });

  it('refuses anything else', () => {
    for (const bad of [undefined, '', 'burgundy', 'pink', 'purple', 'ORANGE', '#5a1621', 3, {}]) expect(isPassportColour(bad), String(bad)).toBe(false);
  });

  it('offers the colours real passports come in', () => {
    // Pink (19 Dec 2026) and purple (21 Dec 2026), the user's wishes
    expect(PASSPORT_COLOURS).toEqual(['BURGUNDY', 'NAVY', 'BLACK', 'GREEN', 'BLUE', 'TAN', 'PINK', 'PURPLE']);
  });
});

// 27 Nov 2026, the user's wish: "we need an option for silver or gold lettering"; bronze on 21 Dec
// 2026: "i need bronze lettering option"
describe('isPassportLettering', () => {
  it('takes gold, silver or bronze, or null for the plan’s own', () => {
    expect(PASSPORT_LETTERINGS).toEqual(['GOLD', 'SILVER', 'BRONZE']);
    for (const lettering of [...PASSPORT_LETTERINGS, null]) expect(isPassportLettering(lettering)).toBe(true);
  });

  it('refuses anything else', () => {
    for (const bad of [undefined, '', 'gold', 'bronze', 'COPPER', 'NAVY', 1, []]) expect(isPassportLettering(bad), String(bad)).toBe(false);
  });
});
