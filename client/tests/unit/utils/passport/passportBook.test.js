import { describe, expect, it } from 'vitest';
import {
  BOOK_MAX_PX,
  BOOK_MIN_PX,
  STAMP_SHAPES,
  BOOK_TALLER,
  PAGE_ZOOM_MIN,
  PAGE_ZOOM_STEPS,
  PAGE_ZOOM_WITH_BAR,
  PASSPORT_SHAPE,
  PHONE_BOOK_MIN_PX,
  bookFitHeight,
  pageZoom,
  phoneBookFit,
  bookLeaves,
  hashOf,
  passportCover,
  photoCountText,
  stampDate,
  stampDescription,
  stampLook,
  stampShape,
  visaLeafIndex,
} from '@/utils/passport/passportBook';
import { STAMP_GEOMETRY, fitDateLine, fitName } from '@/utils/passport/stampShapes';

describe('hashOf', () => {
  it('gives the same unsigned 32-bit number for the same text', () => {
    expect(hashOf('landmark-1')).toBe(hashOf('landmark-1'));
    expect(hashOf('landmark-1')).not.toBe(hashOf('landmark-2'));
    expect(hashOf(42)).toBe(hashOf('42'));
    const value = hashOf('Ω emoji 🗺️');
    expect(Number.isInteger(value) && value >= 0 && value < 2 ** 32).toBe(true);
  });
});

describe('passportCover', () => {
  it('dresses the cover by the owner’s plan, Economy’s when it’s missing', () => {
    expect(passportCover({ id: 'FREE' })).toEqual({ label: 'Economy', look: 'passport-economy', frame: null });
    expect(passportCover({ id: 'REGULAR' })).toEqual({ label: 'Business Class', look: 'passport-business', frame: 'blind' });
    expect(passportCover({ id: 'PREMIUM' })).toEqual({ label: 'First Class', look: 'passport-first', frame: 'foil' });
    expect(passportCover(null).look).toBe('passport-economy');
    expect(passportCover({ id: 'GOLD' }).look).toBe('passport-economy');
  });
});

describe('stampLook', () => {
  it('gives a landmark the same shape, tilt and ink every time', () => {
    expect(stampLook('colosseum')).toEqual(stampLook('colosseum'));
  });

  it('keeps the tilt within ten degrees and uses every shape across many stamps', () => {
    const shapes = new Set();
    const inks = new Set();
    for (let i = 0; i < 200; i++) {
      const look = stampLook(`italy-${i}`);
      expect(STAMP_SHAPES).toContain(look.shape);
      expect(Number.isInteger(look.tilt)).toBe(true);
      expect(Math.abs(look.tilt)).toBeLessThanOrEqual(10);
      shapes.add(look.shape);
      inks.add(look.ink);
    }
    expect(shapes.size).toBe(STAMP_SHAPES.length);
    expect([...inks].sort()).toEqual(['text-colour6', 'text-colour7', 'text-stamp-purple', 'text-status-good']);
  });

  // 17 Dec 2026, the user's wish: the diamond, hexagon and octagon joined the first four shapes,
  // each a seventh of the stamps, and a stamp that keeps one of the first four keeps its own
  it('gives three stamps in seven a new shape and every other stamp the shape it had', () => {
    const counts = Object.fromEntries(STAMP_SHAPES.map((shape) => [shape, 0]));
    for (let i = 0; i < 7000; i++) {
      const id = `stamp-${i}`;
      const was = ['circle', 'oval', 'rectangle', 'triangle'][hashOf(id) % 4];
      const { shape } = stampLook(id);
      if (!['diamond', 'hexagon', 'octagon'].includes(shape)) expect(shape).toBe(was);
      counts[shape] += 1;
    }
    for (const shape of STAMP_SHAPES) {
      expect(counts[shape]).toBeGreaterThan(850);
      expect(counts[shape]).toBeLessThan(1150);
    }
  });

  it('picks a shape from the hash alone', () => {
    expect(stampShape(0)).toBe('circle');
    expect(stampShape((4 << 20) >>> 0)).toBe('diamond');
    expect(stampShape(((5 << 20) | 3) >>> 0)).toBe('hexagon');
    expect(stampShape(((6 << 20) | 1) >>> 0)).toBe('octagon');
    expect(stampShape(((2 << 20) | 3) >>> 0)).toBe('triangle');
  });

  // 14 Dec 2026, the user's wishes: no brown stamps, then purple in brown's place, so the
  // stamps that were brown are purple and the others as they were
  it('inks purple the stamps that were brown, never brown, and keeps every other stamp’s ink', () => {
    const oldInks = ['text-colour6', 'text-colour7', 'text-colour9', 'text-status-good'];
    let purple = 0;
    for (let i = 0; i < 400; i++) {
      const id = `stamp-${i}`;
      const was = oldInks[(hashOf(id) >>> 9) % 4];
      const { ink } = stampLook(id);
      expect(ink).not.toBe('text-colour9');
      expect(ink).toBe(was === 'text-colour9' ? 'text-stamp-purple' : was);
      if (ink === 'text-stamp-purple') purple += 1;
    }
    expect(purple).toBeGreaterThan(50);
  });
});

describe('words', () => {
  it('prints a stamp’s date as a rubber stamp does', () => {
    expect(stampDate('2019-04-12')).toBe('12 APR 2019');
    expect(stampDate(null)).toBe('');
  });

  it('counts photos', () => {
    expect(photoCountText(1)).toBe('1 photo');
    expect(photoCountText(0)).toBe('0 photos');
    expect(photoCountText(3)).toBe('3 photos');
  });

  it('describes a stamp for a screen reader', () => {
    expect(stampDescription({ name: 'Colosseum', stampedOn: '2019-04-12', isUnesco: true, photoCount: 2 })).toBe(
      'Colosseum, stamped 12 Apr 2019, UNESCO World Heritage Site, 2 photos',
    );
    expect(stampDescription({ name: 'Big Ben', stampedOn: null, isUnesco: false, photoCount: 1 })).toBe('Big Ben, stamped, 1 photo');
  });
});

describe('bookLeaves', () => {
  const MUM = { id: 'm', name: 'Mum' };
  const DAD = { id: 'd', name: 'Dad' };
  const LILY = { id: 'l', name: 'Lily' };

  it('orders the cover, the travellers, a visa page per country and the totals', () => {
    const pages = [{ countryCode: 'FR' }, { countryCode: 'XE' }];
    expect(bookLeaves({ pages })).toEqual([
      { key: 'cover', kind: 'cover', label: 'Cover' },
      // A map with no travellers has one empty page for them
      { key: 'travellers', kind: 'travellers', label: 'Travellers', travellers: [] },
      { key: 'visa-FR', kind: 'visa', label: 'France', page: pages[0] },
      { key: 'visa-XE', kind: 'visa', label: 'England', page: pages[1] },
      { key: 'totals', kind: 'totals', label: 'Totals' },
    ]);
  });

  // One passport per map, everyone in it, a page each (29 Nov 2026, the user's wish: "parents on
  // the first pages and children on as many pages as needed")
  it('gives the travellers a page each in the API’s order: two a spread on a wide screen, one a page on a phone', () => {
    const passport = { pages: [], travellers: [MUM, DAD, LILY] };
    expect(bookLeaves(passport).filter((leaf) => leaf.kind === 'travellers')).toEqual([
      { key: 'travellers-m', kind: 'travellers', label: 'Mum and Dad', travellers: [MUM, DAD] },
      { key: 'travellers-l', kind: 'travellers', label: 'Lily', travellers: [LILY] },
    ]);
    expect(bookLeaves(passport, { perLeaf: 1 }).filter((leaf) => leaf.kind === 'travellers').map((leaf) => leaf.label)).toEqual(['Mum', 'Dad', 'Lily']);
  });

  // 1 Jan 2027, the user's wish: "Add a pet to the passport"
  it('puts the pets’ pages after the travellers’, before the visas, as many a leaf as the travellers', () => {
    const REX = { id: 'rex', name: 'Rex' };
    const TIBBS = { id: 'tibbs', name: 'Tibbs' };
    const BUN = { id: 'bun', name: 'Bun' };
    const passport = { pages: [{ countryCode: 'FR' }], travellers: [MUM], pets: [REX, TIBBS, BUN] };
    expect(bookLeaves(passport).map((leaf) => leaf.key)).toEqual(['cover', 'travellers-m', 'pets-rex', 'pets-bun', 'visa-FR', 'totals']);
    expect(bookLeaves(passport).filter((leaf) => leaf.kind === 'pets')).toEqual([
      { key: 'pets-rex', kind: 'pets', label: 'Rex and Tibbs', pets: [REX, TIBBS] },
      { key: 'pets-bun', kind: 'pets', label: 'Bun', pets: [BUN] },
    ]);
    expect(bookLeaves(passport, { perLeaf: 1 }).filter((leaf) => leaf.kind === 'pets').map((leaf) => leaf.label)).toEqual(['Rex', 'Tibbs', 'Bun']);
    // No pets, no page
    expect(bookLeaves({ ...passport, pets: [] }).some((leaf) => leaf.kind === 'pets')).toBe(false);
  });
});

describe('visaLeafIndex', () => {
  const leaves = bookLeaves({ pages: [{ countryCode: 'FR' }, { countryCode: 'XE' }] });

  it('finds a place’s visa page among the leaves (the celebration opens the passport there)', () => {
    expect(visaLeafIndex(leaves, 'FR')).toBe(2);
    expect(visaLeafIndex(leaves, 'XE')).toBe(3);
  });

  it('finds none for a place with no page, or no place', () => {
    expect(visaLeafIndex(leaves, 'JP')).toBe(-1);
    expect(visaLeafIndex(leaves, null)).toBe(-1);
    expect(visaLeafIndex(leaves, '')).toBe(-1);
  });
});

describe('STAMP_GEOMETRY', () => {
  it('draws every stamp shape, with its name curve, date curve and marks', () => {
    expect(Object.keys(STAMP_GEOMETRY).sort()).toEqual([...STAMP_SHAPES].sort());
    for (const shape of Object.values(STAMP_GEOMETRY)) {
      expect(shape.width).toBeGreaterThan(0);
      expect(shape.height).toBeGreaterThan(0);
      expect(shape.name.d).toMatch(/^M/);
      expect(shape.name.length).toBeGreaterThan(0);
      expect(shape.name.max).toBeGreaterThan(0);
      expect(shape.date.d).toMatch(/^M/);
      expect(shape.marks.length).toBeGreaterThan(0);
    }
  });
});

// 16 Dec 2026, the user's wish: the country's own name after the date ("12 APR 2019 • 日本")
describe('fitDateLine', () => {
  const japan = { lang: 'ja', name: '日本' };

  it('sets the date alone at its usual size, and nothing with neither', () => {
    expect(fitDateLine('12 APR 2019', null, 133)).toEqual({ size: 11, own: null });
    expect(fitDateLine('', null, 133)).toBeNull();
  });

  it('puts the own name after the date at its script’s scale, smaller only when the curve needs it', () => {
    expect(fitDateLine('12 APR 2019', japan, 157)).toEqual({ size: 11, own: japan, ownScale: 1 });
    const arabic = fitDateLine('12 APR 2019', { lang: 'ar', name: 'مصر' }, 157);
    expect(arabic.ownScale).toBe(1.35);
    const tight = fitDateLine('12 APR 2019', { lang: 'de', name: 'DEUTSCHLAND' }, 157);
    expect(tight.own.name).toBe('DEUTSCHLAND');
    expect(tight.size).toBeLessThan(11);
    expect(tight.size).toBeGreaterThanOrEqual(7.5);
  });

  it('leaves an own name off when even the smallest size can’t hold it, so the date keeps its size', () => {
    const long = { lang: 'ar', name: 'الإمارات العربية المتحدة' };
    expect(fitDateLine('12 SEPT 2019', long, 60)).toEqual({ size: 11, own: null });
  });

  it('sets the own name alone where there’s no date', () => {
    expect(fitDateLine('', japan, 133)).toEqual({ size: 11, own: japan, ownScale: 1 });
  });
});

describe('fitName', () => {
  const curve = { length: 230, max: 14 };

  it('sets a short name in capitals at the largest size', () => {
    expect(fitName('Petra', curve)).toEqual({ text: 'PETRA', size: 14 });
  });

  it('sets a longer name smaller so it fits', () => {
    const { text, size } = fitName('Historic Centre of Rome', curve);
    expect(text).toBe('HISTORIC CENTRE OF ROME');
    expect(size).toBeLessThan(14);
    expect(size).toBeGreaterThanOrEqual(7.5);
    expect(size * text.length * 0.82).toBeCloseTo(230, 5);
  });

  it('cuts a name too long even at the smallest size, with an ellipsis', () => {
    const name = 'Archaeological Ensemble of the Bend of the Boyne and Its Surrounding Monuments';
    const { text, size } = fitName(name, curve);
    expect(size).toBe(7.5);
    expect(text.endsWith('…')).toBe(true);
    expect(text.length).toBeLessThanOrEqual(Math.floor(230 / (7.5 * 0.82)));
    expect(name.toUpperCase().startsWith(text.slice(0, -1))).toBe(true);
  });
});

describe('bookFitHeight', () => {
  // 27 Nov 2026, the user's wish: on a laptop the book looked short, so 10% taller
  it('makes the book 10% taller than the room left above its page bar on the first view (1440×900, under the title card)', () => {
    // 900 less the bar (72), the gap above it (16) and under it (8), less the book's top: 539
    expect(BOOK_TALLER).toBe(1.1);
    expect(bookFitHeight({ viewport: 900, top: 265, bar: 72 })).toBe(593);
  });

  it('stays 40rem where there’s room', () => {
    expect(BOOK_MAX_PX).toBe(640);
    expect(bookFitHeight({ viewport: 1080, top: 265, bar: 72 })).toBe(BOOK_MAX_PX);
    expect(bookFitHeight({ viewport: 2000, top: 0, bar: 72 })).toBe(BOOK_MAX_PX);
  });

  it('never below 28rem, so a spread’s pages aren’t cramped, while book and bar still fit once scrolled to', () => {
    expect(bookFitHeight({ viewport: 720, top: 265, bar: 72 })).toBe(BOOK_MIN_PX);
    expect(BOOK_MIN_PX + 72 + 16 + 8).toBeLessThanOrEqual(720);
  });

  // 8 Dec 2026, the user's report: on a phone held sideways the book was squeezed to fit, and
  // its closed cover ran down over the page bar and the cards under it
  it('on a screen too short for both (a phone held sideways), keeps 28rem and lets the page scroll to the bar', () => {
    expect(bookFitHeight({ viewport: 500, top: 265, bar: 72 })).toBe(BOOK_MIN_PX);
    expect(bookFitHeight({ viewport: 412, top: 324, bar: 76 })).toBe(BOOK_MIN_PX);
    expect(bookFitHeight({ viewport: 200, top: 100, bar: 72 })).toBe(BOOK_MIN_PX);
  });

  // 11 Dec 2026, the user's wishes: "make the passport a little taller so the person pages dont
  // need to scroll", then "its too tall now with loads of blank space" at a fixed 42rem
  describe('as tall as its travellers’ pages need', () => {
    // A laptop's window: the title card puts the book's top 340 pixels down, the bar 68 tall
    const laptop = { viewport: 909, top: 340, bar: 68 };

    it('grows to the travellers’ pages’ height, and no taller', () => {
      expect(bookFitHeight(laptop)).toBe(525);
      // Few details (no date of birth or home), then every one
      expect(bookFitHeight({ ...laptop, need: 600 })).toBe(600);
      expect(bookFitHeight({ ...laptop, need: 648 })).toBe(648);
    });

    it('past 40rem where the screen has room for it and its bar', () => {
      expect(bookFitHeight({ viewport: 1080, top: 340, bar: 68, need: 700 })).toBe(700);
    });

    it('never smaller than it would be: a page needing less leaves the usual height', () => {
      expect(bookFitHeight({ ...laptop, need: 400 })).toBe(525);
      expect(bookFitHeight({ viewport: 1080, top: 265, bar: 72, need: 600 })).toBe(BOOK_MAX_PX);
    });

    it('only as far as book and bar still fit once scrolled to', () => {
      // 720 less the bar (68), the gap (16), 8 over the book and 8 under the bar
      expect(bookFitHeight({ viewport: 720, top: 340, bar: 68, need: 648 })).toBe(620);
      // A phone held sideways keeps 28rem
      expect(bookFitHeight({ viewport: 412, top: 324, bar: 76, need: 648 })).toBe(BOOK_MIN_PX);
    });
  });
});

// 19 Dec 2026, the user's wish: "the passports first page needs to fit in the screen on the
// phones, this could be taller and still fit on the screen and not have a scrollbar. if we need
// to make stuff smaller on very small phones we can do that also. other pages can scroll but the
// cover and this first page need to fit on screen"
describe('pageZoom', () => {
  it('is 1 for a page that fits, or one not measured', () => {
    expect(pageZoom({ need: 600, content: 500 }, 600)).toBe(1);
    expect(pageZoom({ need: 0, content: 0 }, 400)).toBe(1);
  });

  it('scales the full-size page down exactly to fit, less a pixel for rounding', () => {
    // 100 of head, number and edges; 639 left for 600 of content
    expect(pageZoom({ need: 700, content: 600 }, 740)).toBe(1);
    expect(pageZoom({ need: 700, content: 600 }, 640)).toBe(0.898);
  });

  it('takes a larger step where its content, laid out for it, fits', () => {
    const steps = [
      { zoom: 0.95, content: 590 },
      { zoom: 0.9, content: 560 },
    ];
    // 0.95: 560.5 > 539; 0.9: 504 fits
    expect(pageZoom({ need: 700, content: 600, steps }, 640)).toBe(0.9);
    // A step that doesn't fit never beats the exact scale
    expect(pageZoom({ need: 700, content: 600, steps: [{ zoom: 0.95, content: 590 }] }, 640)).toBe(0.898);
  });

  it('never draws a page smaller than the last step: below it, it scrolls', () => {
    expect(PAGE_ZOOM_MIN).toBe(PAGE_ZOOM_STEPS.at(-1));
    expect(pageZoom({ need: 1000, content: 900 }, 400)).toBe(PAGE_ZOOM_MIN);
  });
});

describe('phoneBookFit', () => {
  const page = (need, content, steps = []) => ({ key: 'travellers-t1', need, content, steps });

  it('is a passport’s shape at the screen’s width when the first page needs no more', () => {
    expect(PASSPORT_SHAPE).toBe(125 / 88);
    expect(phoneBookFit({ viewport: 900, bar: 68, width: 400, pages: [page(500, 400)] })).toEqual({ height: 568, zooms: {} });
  });

  it('is taller where the first page needs it, as far as book and bar fit the screen (the user’s phone)', () => {
    // 711 less the bar (68), the gap (16), 8 over the book and 8 under the bar: 611
    expect(phoneBookFit({ viewport: 711, bar: 68, width: 379, pages: [page(608, 535)] })).toEqual({ height: 608, zooms: {} });
    expect(phoneBookFit({ viewport: 711, bar: 68, width: 379, pages: [page(650, 577)] })).toEqual({ height: 611, zooms: { 'travellers-t1': 0.93 } });
  });

  it('draws a page still too tall smaller, its bar staying on the screen', () => {
    const steps = [
      { zoom: 0.95, content: 520 },
      { zoom: 0.9, content: 505 },
    ];
    // 564 tall with the bar: 490 left for the content; 0.915 scaled, 0.9 the step that fits
    expect(phoneBookFit({ viewport: 664, bar: 68, width: 358, pages: [page(608, 535, steps)] })).toEqual({ height: 564, zooms: { 'travellers-t1': 0.915 } });
  });

  it('on a small phone, takes the whole screen before a page is drawn smaller than 0.85, the bar a scroll below', () => {
    expect(PAGE_ZOOM_WITH_BAR).toBe(0.85);
    // With the bar, 460 tall: 386 for 567, 0.68. The whole screen less 8 above and below: 544
    expect(phoneBookFit({ viewport: 560, bar: 68, width: 328, pages: [page(640, 567)] })).toEqual({ height: 544, zooms: { 'travellers-t1': 0.828 } });
  });

  it('is shorter than a passport’s shape where the screen is (the cover narrower, in the middle)', () => {
    expect(phoneBookFit({ viewport: 560, bar: 68, width: 375, pages: [page(450, 380)] })).toEqual({ height: 460, zooms: {} });
  });

  it('gives every travellers’ page its own zoom, and keeps the bar while each is 0.85 or more', () => {
    const pages = [page(650, 577), { key: 'travellers-t2', need: 600, content: 527 }];
    expect(phoneBookFit({ viewport: 711, bar: 68, width: 379, pages })).toEqual({ height: 611, zooms: { 'travellers-t1': 0.93 } });
  });

  // 8 Dec 2026, the user's report: on a phone held sideways the cover ran past the book's foot
  it('held sideways, never under the cover’s room, and its pages not drawn smaller as the book can’t fit the screen anyway', () => {
    expect(PHONE_BOOK_MIN_PX).toBe(420);
    expect(phoneBookFit({ viewport: 375, bar: 68, width: 603, pages: [page(600, 520)] })).toEqual({ height: PHONE_BOOK_MIN_PX, zooms: {} });
  });
});
