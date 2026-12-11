// A traveller's passport page (25 Nov 2026, the user's wish; src/utils/travellerPassport.js):
// the photo's crop, the drawn signature, and when they started travelling. Pure.
import { describe, expect, it } from 'vitest';
import {
  PORTRAIT_PICTURE_MAX_BYTES,
  PORTRAIT_ZOOM_MAX,
  SIGNATURE_MAX_LENGTH,
  checkPortraitPicture,
  parsePortrait,
  parseSignature,
  passportTravellerOrder,
  travellingSince,
} from '../src/utils/travellerPassport.js';

const PHOTO = '0f0e8a8e-5a1b-4c3d-9e7f-1234567890ab';

describe('parsePortrait', () => {
  it('takes a photo with its crop, rounded, or the middle and no zoom when left out', () => {
    expect(parsePortrait({ photoId: PHOTO, focusX: 0.33333, focusY: 1, zoom: 2.5 })).toEqual({
      value: { photoId: PHOTO, focusX: 0.333, focusY: 1, zoom: 2.5 },
    });
    expect(parsePortrait({ photoId: PHOTO })).toEqual({ value: { photoId: PHOTO, focusX: 0.5, focusY: 0.5, zoom: 1 } });
  });

  it('takes null to take it off', () => {
    expect(parsePortrait(null)).toEqual({ value: null });
  });

  it('refuses anything else: no photo id, a crop outside the photo, too far zoomed', () => {
    for (const bad of [
      undefined,
      'photo',
      [],
      { photoId: 'not-an-id' },
      { photoId: PHOTO, focusX: -0.1 },
      { photoId: PHOTO, focusY: 1.01 },
      { photoId: PHOTO, zoom: 0.9 },
      { photoId: PHOTO, zoom: PORTRAIT_ZOOM_MAX + 0.1 },
      { photoId: PHOTO, zoom: '2' },
      { photoId: PHOTO, focusX: Number.NaN },
    ]) {
      expect(parsePortrait(bad), JSON.stringify(bad)).toEqual({ error: true });
    }
  });

  // 11 Dec 2026, the user's wish: "i should also be allowed to upload one"
  it('takes a picture uploaded for it by its key, or the one it has placed again, each with its crop', () => {
    const key = 'myplanetview/portraits/map-1/face-abc.webp';
    expect(parsePortrait({ key, focusX: 0.25, zoom: 3 })).toEqual({ value: { key, focusX: 0.25, focusY: 0.5, zoom: 3 } });
    expect(parsePortrait({ current: true, focusY: 0.12345 })).toEqual({ value: { current: true, focusX: 0.5, focusY: 0.123, zoom: 1 } });
  });

  it('refuses a key that isn’t one, `current` that isn’t true, or more than one choice', () => {
    for (const bad of [
      { key: '' },
      { key: 42 },
      { key: 'k'.repeat(513) },
      { current: false },
      { current: 'yes' },
      { photoId: PHOTO, key: 'myplanetview/portraits/m/face-a.webp' },
      { photoId: PHOTO, current: true },
      { key: 'myplanetview/portraits/m/face-a.webp', current: true },
      { focusX: 0.5 },
      { key: 'myplanetview/portraits/m/face-a.webp', zoom: 5 },
    ]) {
      expect(parsePortrait(bad), JSON.stringify(bad)).toEqual({ error: true });
    }
  });
});

describe('checkPortraitPicture', () => {
  it('takes a JPEG, PNG or WebP of 5 MB at most, its exact size given', () => {
    for (const contentType of ['image/jpeg', 'image/png', 'image/webp']) expect(checkPortraitPicture({ contentType, bytes: 1000 })).toBeNull();
    expect(checkPortraitPicture({ contentType: 'image/webp', bytes: PORTRAIT_PICTURE_MAX_BYTES })).toBeNull();
  });

  it('says what’s wrong with anything else', () => {
    expect(checkPortraitPicture({ contentType: 'image/svg+xml', bytes: 10 })).toBe('portraitPictureType');
    expect(checkPortraitPicture({ contentType: 'image/heic', bytes: 10 })).toBe('portraitPictureType');
    expect(checkPortraitPicture({ contentType: 'image/jpeg', bytes: 0 })).toBe('portraitPictureInvalid');
    expect(checkPortraitPicture({ contentType: 'image/jpeg', bytes: 1.5 })).toBe('portraitPictureInvalid');
    expect(checkPortraitPicture({ contentType: 'image/jpeg', bytes: PORTRAIT_PICTURE_MAX_BYTES + 1 })).toBe('portraitPictureTooLarge');
  });
});

describe('parseSignature', () => {
  it('takes straight strokes inside the box, written the same way to tenths', () => {
    expect(parseSignature('M10 50 L 20.25 40.04 L30,45 M100 10L110.5 20')).toEqual({ value: 'M10 50L20.3 40L30 45M100 10L110.5 20' });
    expect(parseSignature('M0 0L300 100')).toEqual({ value: 'M0 0L300 100' });
  });

  it('takes null or nothing to take it off', () => {
    expect(parseSignature(null)).toEqual({ value: null });
    expect(parseSignature('')).toEqual({ value: null });
  });

  it('refuses a path that isn’t only straight strokes in the box', () => {
    for (const bad of [
      'L10 10L20 20',
      'M10 10',
      'M10 10 L 20',
      'M10 10L301 20',
      'M10 10L20 101',
      'M-1 10L20 20',
      'M10 10C20 20 30 30 40 40',
      'x M10 10L20 20',
      '<script>',
      42,
      `M1 1${'L2 2'.repeat(SIGNATURE_MAX_LENGTH / 4)}`,
    ]) {
      expect(parseSignature(bad), String(bad).slice(0, 30)).toEqual({ error: true });
    }
  });
});

describe('travellingSince', () => {
  it('is the earliest start of the trips they were on, leaving out planned ones and undated', () => {
    expect(
      travellingSince([
        { status: 'COMPLETED', startDate: new Date('2014-06-01') },
        { status: 'PLANNED', startDate: new Date('2001-01-01') },
        { status: 'ACTIVE', startDate: '2012-03-04' },
        { status: 'COMPLETED', startDate: null },
      ]),
    ).toEqual(new Date('2012-03-04'));
    expect(travellingSince([{ status: 'PLANNED', startDate: new Date('2027-01-01') }])).toBeNull();
    expect(travellingSince([])).toBeNull();
  });
});

// One passport per map (29 Nov 2026, the user's wish: "parents on the first pages and children
// on as many pages as needed")
describe('passportTravellerOrder', () => {
  const t = (name, { userId = null, birthDate = null } = {}) => ({ name, userId, birthDate });
  const names = (list) => list.map((traveller) => traveller.name);

  it('puts the owner and co-owners first, as the map lists them, then the rest oldest first, then those with no date of birth', () => {
    const map = [t('Cy'), t('Lily', { birthDate: new Date('2016-05-01') }), t('Dad', { userId: 'u-dad' }), t('Tom', { birthDate: '2012-01-30' }), t('Mum', { userId: 'u-mum' }), t('Dee')];
    expect(names(passportTravellerOrder(map, ['u-mum', 'u-dad']))).toEqual(['Dad', 'Mum', 'Tom', 'Lily', 'Cy', 'Dee']);
  });

  it('a child with an account of their own is still a child', () => {
    expect(names(passportTravellerOrder([t('Teen', { userId: 'u-teen', birthDate: '2009-01-01' }), t('Mum', { userId: 'u-mum' })], ['u-mum']))).toEqual(['Mum', 'Teen']);
  });

  it('keeps a solo or couple’s map as it is, and never changes the list it was given', () => {
    const couple = [t('Sam', { userId: 'u-sam' }), t('Alex', { userId: 'u-alex' })];
    expect(names(passportTravellerOrder(couple, ['u-sam', 'u-alex']))).toEqual(['Sam', 'Alex']);
    const list = [t('B', { birthDate: '2001-01-01' }), t('A', { birthDate: '1990-01-01' })];
    expect(names(passportTravellerOrder(list))).toEqual(['A', 'B']);
    expect(names(list)).toEqual(['B', 'A']);
    expect(passportTravellerOrder([], [null])).toEqual([]);
  });
});
