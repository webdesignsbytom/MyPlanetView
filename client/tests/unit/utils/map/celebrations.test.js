// @vitest-environment node
// The celebration screen's rules (src/utils/map/celebrations.js; 24 Nov 2026, the user's wish):
// when it shows, and its stars.
import { describe, expect, it } from 'vitest';
import {
  CELEBRATION_KICKERS,
  STAR_INKS,
  burstStars,
  CELEBRATION_PASS_IN_S,
  CELEBRATION_STAMP_S,
  CELEBRATION_TIMING,
  CONFETTI_COUNT,
  CONFETTI_INKS,
  CONFETTI_SPREAD_MS,
  confettiPieces,
  celebratesStamp,
  celebratesVisit,
  celebrationOutlineCode,
  completesPlace,
  completionText,
  completionTitle,
  countryCelebrationText,
  countryCelebrationTitle,
  countryPassWords,
  destinationWords,
  factSpans,
  landmarkPassWords,
  passLabel,
  passportPageOf,
  todayDay,
} from '@/utils/map/celebrations';

describe('celebratesVisit', () => {
  it('is a country going to visited or lived in from neither', () => {
    expect(celebratesVisit(null, 'VISITED')).toBe(true);
    expect(celebratesVisit(undefined, 'LIVED')).toBe(true);
    expect(celebratesVisit('WANT_TO_GO', 'VISITED')).toBe(true);
  });

  it('is never a change between visited and lived, a wish, or a status taken off', () => {
    expect(celebratesVisit('VISITED', 'LIVED')).toBe(false);
    expect(celebratesVisit('LIVED', 'VISITED')).toBe(false);
    expect(celebratesVisit(null, 'WANT_TO_GO')).toBe(false);
    expect(celebratesVisit('VISITED', null)).toBe(false);
  });
});

describe('celebratesStamp', () => {
  it('is a landmark the passport hadn’t stamped yet', () => {
    const stamped = new Set(['a']);
    expect(celebratesStamp('b', stamped)).toBe(true);
    expect(celebratesStamp('a', stamped)).toBe(false);
    expect(celebratesStamp('', stamped)).toBe(false);
    expect(celebratesStamp('b', undefined)).toBe(true);
  });
});

// 15 Dec 2026, the user's wish: "after completing all the items from a country ... another
// animation ... saying you completed a country"
describe('completesPlace', () => {
  const ICELAND = [{ id: 'surtsey' }, { id: 'thingvellir' }, { id: 'vatnajokull' }];

  it('is the stamp that leaves none of its place’s landmarks unstamped', () => {
    expect(completesPlace('surtsey', ICELAND, new Set(['thingvellir', 'vatnajokull']))).toBe(true);
    // A place with one landmark: its first stamp
    expect(completesPlace('gold', [{ id: 'gold' }], new Set())).toBe(true);
  });

  it('is never a stamp that leaves some to go, or one not of that place', () => {
    expect(completesPlace('surtsey', ICELAND, new Set(['thingvellir']))).toBe(false);
    expect(completesPlace('surtsey', ICELAND, undefined)).toBe(false);
    expect(completesPlace('eiffel', ICELAND, new Set(['surtsey', 'thingvellir', 'vatnajokull']))).toBe(false);
    expect(completesPlace('', [{ id: '' }], new Set())).toBe(false);
    expect(completesPlace('surtsey', [], new Set())).toBe(false);
    expect(completesPlace('surtsey', null, new Set())).toBe(false);
  });
});

describe('a place completed’s heading and words', () => {
  it('say you completed it, with “the” where a name takes it', () => {
    expect(completionTitle('Iceland')).toBe('You completed Iceland!');
    expect(completionTitle('United Kingdom')).toBe('You completed the United Kingdom!');
  });

  it('say how many landmarks are stamped, and that it’s gold', () => {
    expect(completionText('Iceland', 3)).toBe('All 3 of its landmarks are stamped in your passport: gold for Iceland.');
    expect(completionText('Netherlands', 12)).toBe('All 12 of its landmarks are stamped in your passport: gold for the Netherlands.');
    expect(completionText('Lesotho', 1)).toBe('Its one landmark is stamped in your passport: gold for Lesotho.');
    expect(completionText('Estonia', 2)).toBe('Both its landmarks are stamped in your passport: gold for Estonia.');
  });
});

// 17 Dec 2026, the user's report: Bali's outline was a jagged polygon. The place whose outline
// is drawn is the one whose detailed outline the map page fetches before the screen opens.
describe('celebrationOutlineCode', () => {
  // 21 Dec 2026, the user's choice: a bucket list tick's outline is always there, its photo beside it
  it('is a country’s, a place completed’s, and a bucket list tick’s place, with its photo or without', () => {
    expect(celebrationOutlineCode({ kind: 'country', code: 'XB', status: 'LIVED' })).toBe('XB');
    expect(celebrationOutlineCode({ kind: 'complete', code: 'IS', total: 3 })).toBe('IS');
    expect(celebrationOutlineCode({ kind: 'bucket', itemId: 'b1', countryCode: 'CY', photoUrl: null })).toBe('CY');
    expect(celebrationOutlineCode({ kind: 'bucket', itemId: 'b1', countryCode: 'CY', photoUrl: 'blob:x' })).toBe('CY');
  });

  it('is nothing where no outline is drawn: a landmark, a One Shot, a bucket list tick with no place', () => {
    expect(celebrationOutlineCode({ kind: 'landmark', landmarkId: 'l1' })).toBeNull();
    expect(celebrationOutlineCode({ kind: 'oneShot', itemKey: 'lion', countryCode: 'KE' })).toBeNull();
    expect(celebrationOutlineCode({ kind: 'bucket', itemId: 'b1', countryCode: null, photoUrl: 'blob:x' })).toBeNull();
    expect(celebrationOutlineCode({ kind: 'bucket', itemId: 'b1', countryCode: null, photoUrl: null })).toBeNull();
    expect(celebrationOutlineCode(null)).toBeNull();
  });
});

describe('todayDay', () => {
  it('is the day in the viewer’s own time zone, as YYYY-MM-DD', () => {
    expect(todayDay(new Date(2026, 0, 5, 23, 59))).toBe('2026-01-05');
    expect(todayDay(new Date(2026, 10, 24, 0, 1))).toBe('2026-11-24');
  });
});

describe('the words over the name', () => {
  it('say been here, seen it or done it (Life’s One Shots), ticked off (the bucket list) and well done (a place completed); a country’s heading says it itself', () => {
    expect(CELEBRATION_KICKERS).toEqual({ landmark: 'Been here!', seen: 'Seen it!', done: 'Done it!', bucket: 'Ticked off!', complete: 'Well done!' });
  });
});

// 24 Nov 2026, the user's wishes: "You visited France!", and the words name the country
describe('a country’s heading and words', () => {
  it('say you visited it or lived in it, with “the” where a name takes it', () => {
    expect(countryCelebrationTitle('France', 'VISITED')).toBe('You visited France!');
    expect(countryCelebrationTitle('United Kingdom', 'LIVED')).toBe('You lived in the United Kingdom!');
    expect(countryCelebrationTitle('North Pole', 'VISITED')).toBe('You visited the North Pole!');
    expect(countryCelebrationTitle('Azores', 'VISITED')).toBe('You visited the Azores!');
    expect(countryCelebrationTitle('Antarctica', 'VISITED')).toBe('You visited Antarctica!');
  });

  it('name it at the start, with its stamp, and how to date it when it has no date', () => {
    expect(countryCelebrationText('Algeria', 'VISITED', true)).toBe('Algeria now has its own page in your passport, with its entry stamp.');
    expect(countryCelebrationText('Netherlands', 'LIVED', true)).toBe('The Netherlands now has its own page in your passport, with its residence stamp.');
    expect(countryCelebrationText('Algeria', 'VISITED', false)).toBe(
      'Algeria now has its own page in your passport, with its entry stamp. Add the day you first went on its ticket, and the stamp is dated.',
    );
  });
});

// 22 Dec 2026, the user's pick from the design lab: the celebration's ticket a boarding pass
describe('the boarding pass', () => {
  it('prints what happened along its top', () => {
    expect(passLabel('country')).toBe('Boarding pass · Arrived');
    expect(passLabel('landmark')).toBe('Boarding pass · Arrived');
    expect(passLabel('bucket')).toBe('Boarding pass · Bucket list');
    expect(passLabel('complete')).toBe('Boarding pass · Completed');
  });

  it('prints a destination with its code, but never a code only the map has', () => {
    expect(destinationWords('GL', 'Greenland')).toBe('Greenland · GL');
    expect(destinationWords('IC', 'Canary Islands')).toBe('Canary Islands · IC');
    // The UK's nations, the poles, the regions
    expect(destinationWords('XE', 'England')).toBe('England');
    expect(destinationWords('XN', 'North Pole')).toBe('North Pole');
    expect(destinationWords('QS', 'Magnetic South Pole')).toBe('Magnetic South Pole');
    expect(destinationWords('XB', 'Bali')).toBe('Bali');
    expect(destinationWords(null, 'Somewhere')).toBe('Somewhere');
  });

  it('names a place’s passport page, with “the” where its name takes it', () => {
    expect(passportPageOf('France')).toBe('France’s page');
    expect(passportPageOf('Netherlands')).toBe('the Netherlands’ page');
    expect(passportPageOf('Netherlands', { capital: true })).toBe('The Netherlands’ page');
    expect(passportPageOf('United Kingdom', { capital: true })).toBe('The United Kingdom’s page');
  });

  it('says on its stub where the stamp went', () => {
    expect(countryPassWords('VISITED')).toBe('Its own page is in your passport now, with its entry stamp.');
    expect(countryPassWords('LIVED')).toBe('Its own page is in your passport now, with its residence stamp.');
    expect(landmarkPassWords('France', '')).toBe('Stamped in your passport, on France’s page.');
    expect(landmarkPassWords('France', 'France')).toBe('Stamped in your passport. France is on your map now, with its own page.');
    expect(landmarkPassWords('Netherlands', 'Netherlands')).toBe('Stamped in your passport. The Netherlands is on your map now, with its own page.');
    // Its landmark not known yet
    expect(landmarkPassWords('', '')).toBe('Stamped in your passport.');
  });

  it('gives a fact the whole row when it would stand alone in it, or is wide', () => {
    const fact = (key, wide = false) => ({ key, wide });
    expect(factSpans([fact('a'), fact('b'), fact('c'), fact('d')])).toEqual([false, false, false, false]);
    expect(factSpans([fact('a'), fact('b'), fact('c')])).toEqual([false, false, true]);
    expect(factSpans([fact('a')])).toEqual([true]);
    // One before a wide one stands alone
    expect(factSpans([fact('a'), fact('b', true)])).toEqual([true, true]);
    expect(factSpans([fact('a'), fact('b'), fact('c', true)])).toEqual([false, false, true]);
    expect(factSpans([fact('a', true), fact('b'), fact('c')])).toEqual([true, false, false]);
    expect(factSpans([])).toEqual([]);
  });
});

describe('burstStars', () => {
  it('bursts the same way each time for one place, and another way for another', () => {
    expect(burstStars('lm-eiffel')).toEqual(burstStars('lm-eiffel'));
    expect(burstStars('lm-eiffel')).not.toEqual(burstStars('FR'));
  });

  it('spreads them round the circle, each within its distance, size, spin and delay, in turn of ink', () => {
    const stars = burstStars('FR', 18);
    expect(stars).toHaveLength(18);
    const quarters = new Set();
    stars.forEach((star, index) => {
      const distance = Math.hypot(star.x, star.y);
      expect(distance).toBeGreaterThanOrEqual(6.9);
      expect(distance).toBeLessThanOrEqual(14.1);
      expect(star.size).toBeGreaterThanOrEqual(0.7);
      expect(star.size).toBeLessThanOrEqual(1.8);
      expect(Math.abs(star.spin)).toBeLessThanOrEqual(180);
      expect(star.delay).toBeGreaterThanOrEqual(0);
      expect(star.delay).toBeLessThanOrEqual(260);
      expect(star.ink).toBe(STAR_INKS[index % STAR_INKS.length]);
      quarters.add(`${Math.sign(star.x)}${Math.sign(star.y)}`);
    });
    // Every quarter of the circle has some
    expect(quarters.size).toBe(4);
  });
});

// 24 Dec 2026, the user's pick from the celebration lab: confetti falls as the plane lands
describe('confettiPieces', () => {
  it('is 155 papers, the same each time for the same place, another place’s its own', () => {
    expect(CONFETTI_COUNT).toBe(155);
    expect(confettiPieces('FR')).toHaveLength(155);
    expect(confettiPieces('FR')).toEqual(confettiPieces('FR'));
    expect(confettiPieces('FR')).not.toEqual(confettiPieces('JP'));
    expect(confettiPieces('FR', 12)).toHaveLength(12);
  });

  it('spreads them along the top, each falling, drifting and turning its own way, in the inks in turn', () => {
    const pieces = confettiPieces('lm-eiffel');
    for (const piece of pieces) {
      expect(piece.left).toBeGreaterThanOrEqual(0);
      expect(piece.left).toBeLessThanOrEqual(100);
      expect(piece.delay).toBeGreaterThanOrEqual(0);
      expect(piece.delay).toBeLessThanOrEqual(2400);
      expect(piece.duration).toBeGreaterThanOrEqual(2600);
      expect(piece.duration).toBeLessThanOrEqual(4400);
      expect(Math.abs(piece.drift)).toBeLessThanOrEqual(6);
      expect(Math.abs(piece.spin)).toBeLessThanOrEqual(720);
      expect(piece.width).toBeGreaterThanOrEqual(0.6);
      expect(piece.width).toBeLessThanOrEqual(1.1);
    }
    expect(pieces.slice(0, CONFETTI_INKS.length).map((piece) => piece.ink)).toEqual(CONFETTI_INKS);
    // Starting over 2.4 s, a second longer than it was, and as thick as the 90 over 1.4 s were
    expect(CONFETTI_SPREAD_MS).toBe(2400);
    expect(Math.max(...pieces.map((piece) => piece.delay))).toBeGreaterThan(2000);
    expect(CONFETTI_COUNT / CONFETTI_SPREAD_MS).toBeGreaterThanOrEqual(90 / 1400);
    // Some round, most strips
    expect(pieces.some((piece) => piece.round)).toBe(true);
    expect(pieces.filter((piece) => piece.round).length).toBeLessThan(pieces.length / 2);
  });
});

// 24 Dec 2026: the landing for a country and a landmark, then "the last 3 ... we want the same basic style"
describe('CELEBRATION_TIMING', () => {
  it('times each celebration: its picture first, the rings with it (a One Shot\'s shine instead), then the confetti and the stars; the stamp a second after the pass comes in', () => {
    expect(Object.keys(CELEBRATION_TIMING).sort()).toEqual(['bucket', 'complete', 'country', 'landmark', 'oneShot']);
    for (const timing of Object.values(CELEBRATION_TIMING)) {
      if (timing !== CELEBRATION_TIMING.oneShot) expect(timing.rings).toBeLessThanOrEqual(timing.picture);
      expect(timing.confetti).toBeGreaterThanOrEqual(timing.picture);
      expect(timing.stars).toBeGreaterThan(timing.confetti);
      // The pass starts sliding in at 0.3 s, and its stamp comes down a second later
      expect(CELEBRATION_PASS_IN_S).toBe(0.3);
      expect(CELEBRATION_STAMP_S).toBe(1.3);
      expect(timing.stamp).toBe(CELEBRATION_STAMP_S);
      // Short: everything in within two seconds
      expect(timing.stars).toBeLessThan(2);
    }
    // A landing waits for the plane (1.6 s); the plane-free ones are quicker, a landmark's pin
    // (25 Dec 2026) quickest
    expect(CELEBRATION_TIMING.landmark).toEqual({ picture: 0.6, rings: 0.55, confetti: 0.7, stars: 0.75, stamp: 1.3 });
    expect(CELEBRATION_TIMING.landmark.picture).toBeLessThan(CELEBRATION_TIMING.country.picture);
    expect(CELEBRATION_TIMING.oneShot.stars).toBeLessThan(CELEBRATION_TIMING.country.stars);
    // A One Shot has no rings: a shine runs across its photo once its print has landed (25 Dec
    // 2026, the user's pick from the lab: "the circles that expand are terrible")
    expect(CELEBRATION_TIMING.oneShot).toEqual({ picture: 0.85, glint: 1, confetti: 0.95, stars: 1, stamp: 1.3 });
    expect(CELEBRATION_TIMING.oneShot.glint).toBeGreaterThan(CELEBRATION_TIMING.oneShot.picture);
    expect(Object.isFrozen(CELEBRATION_TIMING.bucket)).toBe(true);
  });
});
