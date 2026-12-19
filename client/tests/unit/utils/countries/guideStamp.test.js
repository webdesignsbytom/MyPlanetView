// A country guide's entry stamp's foot line (src/utils/countries/guideStamp.js; 19 Dec 2026, the
// user's wish: "a proper stamp design like the one you get for visiting a country"): the guide's
// greeting in the country's words, without the place's name, which the stamp's band carries
import { describe, expect, it } from 'vitest';
import { GUIDE_STAMP_WELCOME, guideStampFoot } from '@/utils/countries/guideStamp';

describe('guideStampFoot', () => {
  it('keeps the greeting and drops the English name', () => {
    expect(guideStampFoot('AO', ['Olá', 'Angola', 'Bem-vindo'])).toBe('OLÁ · BEM-VINDO');
    expect(guideStampFoot('GB', ['Welcome', 'United Kingdom'])).toBe('WELCOME');
  });

  it('drops the country’s own name too, and a name split over two lines', () => {
    expect(guideStampFoot('SE', ['Välkommen', 'Sverige'])).toBe('VÄLKOMMEN');
    expect(guideStampFoot('ES', ['Hola', 'España'])).toBe('HOLA');
    expect(guideStampFoot('BA', ['Dobar dan', 'Bosna i', 'Hercegovina'])).toBe('DOBAR DAN');
  });

  it('takes the marks off a greeting’s ends, and keeps words that aren’t the name', () => {
    expect(guideStampFoot('ES', ['¡Hola!', 'España'])).toBe('HOLA');
    expect(guideStampFoot('KH', ['Chum reap suor', 'Kampuchea'])).toBe('CHUM REAP SUOR · KAMPUCHEA');
    expect(guideStampFoot('AR', ['Hola, che', 'Argentina'])).toBe('HOLA, CHE');
  });

  it('says welcome when nothing is left', () => {
    expect(guideStampFoot('AO', ['Angola'])).toBe(GUIDE_STAMP_WELCOME);
    expect(guideStampFoot('AO')).toBe(GUIDE_STAMP_WELCOME);
  });
});
