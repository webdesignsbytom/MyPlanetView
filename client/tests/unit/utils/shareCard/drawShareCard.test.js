import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  CARD_FORMATS,
  CARD_HEIGHT,
  CARD_WIDTH,
  KICKER_SIZE,
  SITE_SIZE,
  TITLE_SIZE,
  cardFormat,
  cardLayout,
  MAP_BOTTOM_NO_ANTARCTICA,
  MAP_BOTTOM_WITH_ANTARCTICA,
  MAP_TOP,
  MAP_WIDTH,
  drawCardPhoto,
  drawCardStats,
  drawMap,
  drawShareCard,
  fittedLabel,
  fittedText,
  font,
  loadFonts,
  nameLines,
  namesOf,
  textLines,
} from '@/utils/shareCard/drawShareCard';
import { FaGlobeAsia } from 'react-icons/fa';
import { iconShape } from '@/utils/shareCard/iconShape';
import { mapCardOptions, mapCardStats } from '@/utils/shareCard/cardOptions';
import { SHARE_CARD_ATLAS as A, SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { UK_NATION_SHAPES } from '@/utils/map/ukNationShapes';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { FakePath2D, fakeContext, fillsOf, textsDrawn, wordsInBands } from './fakeCanvas';
import { photoAsBlob } from '@/utils/postcards/uploadPostcardPicture';
import { medalAspect, medalUrl } from '@/utils/achievements/medalArt';

// A card's photo is fetched as the postcards' are (a bucket list tick's: 10 Dec 2026)
vi.mock('@/utils/postcards/uploadPostcardPicture', () => ({ photoAsBlob: vi.fn() }));

// The medal's picture as a browser makes it (jsdom decodes no pictures), and one that won't
class MedalImage {
  decode() {
    return Promise.resolve();
  }
}
class BrokenImage {
  decode() {
    return Promise.reject(new Error('no'));
  }
}

let contexts;
let blobFor;
beforeEach(() => {
  contexts = [];
  blobFor = (type) => new Blob(['png'], { type });
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
  vi.spyOn(HTMLCanvasElement.prototype, 'toBlob').mockImplementation((callback, type) => callback(blobFor(type)));
});

describe('font and loadFonts', () => {
  it('writes a canvas font', () => {
    expect(font(30)).toBe('30px TravelFont');
    expect(font(28, 'Poppins', '600')).toBe('600 28px Poppins');
  });

  it('waits for the card’s fonts where the browser can, and carries on if one fails', async () => {
    await expect(loadFonts()).resolves.toBeUndefined();
    const load = vi.fn().mockRejectedValue(new Error('offline'));
    Object.defineProperty(document, 'fonts', { value: { load }, configurable: true });
    try {
      await expect(loadFonts()).resolves.toBeUndefined();
      expect(load).toHaveBeenCalledWith('84px TravelFont');
    } finally {
      delete document.fonts;
    }
  });
});

describe('fittedText', () => {
  it('draws at the largest size that fits', () => {
    const ctx = fakeContext();
    expect(fittedText(ctx, 'Short', { x: 10, y: 20, width: 500, max: 40, min: 20, family: 'Poppins' })).toBe(40);
    expect(ctx.fillText).toHaveBeenCalledWith('Short', 10, 20);
  });

  it('shrinks to fit, then cuts it short with an ellipsis at the smallest', () => {
    const ctx = fakeContext();
    // Ten characters at half the size each: 100 px wide at 20
    expect(fittedText(ctx, 'abcdefghij', { x: 0, y: 0, width: 100, max: 40, min: 10, family: 'Poppins' })).toBe(20);
    expect(ctx.fillText).toHaveBeenLastCalledWith('abcdefghij', 0, 0);
    fittedText(ctx, 'a very long title indeed', { x: 0, y: 0, width: 60, max: 20, min: 10, family: 'Poppins' });
    const shown = ctx.fillText.mock.calls.at(-1)[0];
    expect(shown.endsWith('…')).toBe(true);
    expect(ctx.measureText(shown).width).toBeLessThanOrEqual(60);
  });
});

describe('namesOf', () => {
  it('names the places A to Z, leaving out regions and unknown codes', () => {
    expect(namesOf(new Set(['JP', 'XB', 'FR', 'XE', 'AQ', 'ZZ']))).toEqual(['Antarctica', 'England', 'France', 'Japan']);
  });
});

describe('nameLines', () => {
  const ctx = fakeContext();
  ctx.font = '10px Poppins'; // 5 px a character

  it('joins the names on lines no wider than the room', () => {
    expect(nameLines(ctx, ['France', 'Japan', 'Peru'], 1000, 3)).toEqual(['France · Japan · Peru']);
    expect(nameLines(ctx, ['France', 'Japan', 'Peru'], 80, 3)).toEqual(['France · Japan', 'Peru']);
  });

  it('ends the last line with how many more there are when they don’t fit', () => {
    const names = ['France', 'Japan', 'Peru', 'Chile', 'Italy', 'Spain', 'Kenya', 'Nepal', 'Oman'];
    const lines = nameLines(ctx, names, 120, 2);
    expect(lines).toEqual(['France · Japan · Peru', 'Chile · and 5 more']);
    const shown = lines.join(' · ').split(' · ').filter((part) => !part.startsWith('and '));
    const more = Number(/and (\d+) more/.exec(lines[1])[1]);
    expect(shown.length + more).toBe(names.length);
    for (const line of lines) expect(ctx.measureText(line).width).toBeLessThanOrEqual(120);
  });

  it('puts a single name too long for the room on a line of its own', () => {
    expect(nameLines(ctx, ['A very long country name'], 10, 2)).toEqual(['A very long country name']);
  });
});

describe('textLines', () => {
  // The fake canvas measures half the font size a character: 10 characters at 20px is 100
  const ctx = fakeContext();
  ctx.font = '20px Poppins';

  it('wraps whole words to the room', () => {
    expect(textLines(ctx, 'one two three four', 100, 3)).toEqual(['one two', 'three four']);
    expect(textLines(ctx, '  spaced   out  ', 100, 3)).toEqual(['spaced out']);
    expect(textLines(ctx, '', 100, 3)).toEqual([]);
  });

  it('puts a word too long for the room on a line of its own', () => {
    expect(textLines(ctx, 'a Llanfairpwllgwyngyll b', 100, 3)).toEqual(['a', 'Llanfairpwllgwyngyll', 'b']);
  });

  it('cuts the last line short with an ellipsis when the rest doesn’t fit', () => {
    const lines = textLines(ctx, 'one two three four five six seven', 100, 2);
    expect(lines).toHaveLength(2);
    expect(lines[0]).toBe('one two');
    expect(lines[1].endsWith('…')).toBe(true);
    expect(ctx.measureText(lines[1]).width).toBeLessThanOrEqual(100);
  });
});

describe('drawMap', () => {
  const box = { x: 70, y: 262, width: 1000, height: 0 };

  it('colours the places in their pastels, a design’s colour, or a region’s country’s, the rest plain land', () => {
    const ctx = fakeContext();
    const height = drawMap(ctx, { box, highlight: new Set(['FR', 'JP', 'XT']), splitUk: false, colours: { JP: '#abcdef', AU: '#010203' }, withAntarctica: false });
    expect(height).toBe(((MAP_BOTTOM_NO_ANTARCTICA - MAP_TOP) * 1000) / MAP_WIDTH);
    expect(new Set(fillsOf(ctx, COUNTRY_SHAPES.FR))).toEqual(new Set([C.visits[pastelNumberFor('FR') - 1]]));
    expect(new Set(fillsOf(ctx, COUNTRY_SHAPES.JP))).toEqual(new Set(['#abcdef']));
    expect(new Set(fillsOf(ctx, COUNTRY_SHAPES.XT))).toEqual(new Set(['#010203']));
    expect(new Set(fillsOf(ctx, COUNTRY_SHAPES.DE))).toEqual(new Set([C.land]));
    expect(fillsOf(ctx, COUNTRY_SHAPES.AQ)).toEqual([]);
    expect(ctx.strokeRect).toHaveBeenLastCalledWith(70, 262, 1000, 0);
  });

  it('draws Antarctica in ice, and the UK as its nations on a split map', () => {
    const ctx = fakeContext();
    const height = drawMap(ctx, { box, highlight: new Set(['XC']), splitUk: true, colours: {}, withAntarctica: true });
    expect(height).toBe(((MAP_BOTTOM_WITH_ANTARCTICA - MAP_TOP) * 1000) / MAP_WIDTH);
    expect(new Set(fillsOf(ctx, COUNTRY_SHAPES.AQ))).toEqual(new Set([C.ice]));
    // The UK's own outline isn't drawn: none of its shapes that no nation shares
    const nationPaths = new Set(Object.values(UK_NATION_SHAPES).flat());
    expect(fillsOf(ctx, COUNTRY_SHAPES.GB.filter((d) => !nationPaths.has(d)))).toEqual([]);
    expect(new Set(fillsOf(ctx, UK_NATION_SHAPES.XC))).toEqual(new Set([C.visits[pastelNumberFor('XC') - 1]]));
  });

  it('draws a marked micro-state as a dot, and an unmarked one not at all', () => {
    const ctx = fakeContext();
    drawMap(ctx, { box, highlight: new Set(), splitUk: false, colours: {}, withAntarctica: false });
    expect(ctx.arc).not.toHaveBeenCalled();
    drawMap(ctx, { box, highlight: new Set(['MC']), splitUk: false, colours: {}, withAntarctica: false, dotRadius: 5 });
    expect(ctx.arc).toHaveBeenCalledTimes(1);
    expect(ctx.arc.mock.calls[0][2]).toBeCloseTo(5 / (1000 / MAP_WIDTH));
  });
});

// The map's own scale (the same both ways), past the paper's and the watercolour's stretches
const mapScale = (ctx) => ctx.calls.find((c) => c.name === 'scale' && c.args.length === 2 && c.args[0] === c.args[1]).args[0];

// 22 Dec 2026: the goal card's "Countries in Scandinavia" was cut short under its number
describe('fittedLabel', () => {
  const style = { x: 50, y: 200, max: 24, min: 16, family: 'Gelasio', weight: '700' };

  it('draws a name that fits on one line, as big as fits', () => {
    const ctx = fakeContext();
    // Nine characters at half the size each: 108 px wide at 24
    expect(fittedLabel(ctx, 'COUNTRIES', { ...style, width: 150 })).toBe(24);
    expect(ctx.fillText).toHaveBeenCalledTimes(1);
    expect(ctx.fillText).toHaveBeenCalledWith('COUNTRIES', 50, 200);
  });

  it('puts one too long at the smallest size on two lines, split where the longer line is shortest', () => {
    const ctx = fakeContext();
    // 192 px wide at 16; "COUNTRIES IN" and "SCANDINAVIA" are the evenest pair, 120 px at 20
    expect(fittedLabel(ctx, 'COUNTRIES IN SCANDINAVIA', { ...style, width: 150 })).toBe(20);
    expect(ctx.fillText.mock.calls).toEqual([
      ['COUNTRIES IN', 50, 188],
      ['SCANDINAVIA', 50, 215],
    ]);
  });

  it('draws the two lines smaller when they need it, down to the smallest size', () => {
    const ctx = fakeContext();
    // The pair's longer line is 12 characters: 108 px at 18
    expect(fittedLabel(ctx, 'COUNTRIES IN SCANDINAVIA', { ...style, width: 110 })).toBe(18);
    for (const [line] of ctx.fillText.mock.calls) expect(ctx.measureText(line).width).toBeLessThanOrEqual(110);
  });

  it('cuts a line still too long at the smallest size, and a single long word, with "…"', () => {
    const ctx = fakeContext();
    expect(fittedLabel(ctx, 'COUNTRIES IN THE IBERIAN PENINSULA', { ...style, width: 100 })).toBe(16);
    const [first, second] = ctx.fillText.mock.calls.map(([line]) => line);
    expect(ctx.fillText).toHaveBeenCalledTimes(2);
    expect([first, second].some((line) => line.endsWith('…'))).toBe(true);
    const one = fakeContext();
    fittedLabel(one, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', { ...style, width: 100 });
    expect(one.fillText).toHaveBeenCalledTimes(1);
    expect(one.fillText.mock.calls[0][0].endsWith('…')).toBe(true);
  });
});

describe('drawCardStats', () => {
  it('draws a number’s name too long for its column on two lines, not cut short', () => {
    const ctx = fakeContext();
    // Three columns 170 px wide: "COUNTRIES IN SCANDINAVIA" is 192 px at 16 here
    drawCardStats(ctx, {
      layout: { width: 760 },
      top: 0,
      stats: [
        { value: 3, label: 'countries in Scandinavia' },
        { value: 15, label: 'countries' },
        { value: 5, label: 'continents' },
      ],
    });
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(['3', 'COUNTRIES IN', 'SCANDINAVIA', '15', 'COUNTRIES', '5', 'CONTINENTS']);
  });
});

describe('drawShareCard', () => {
  it('draws a 1080 × 1350 PNG with the kicker, title, numbers, names and the site', async () => {
    const blob = await drawShareCard({
      kicker: 'My travel map',
      title: 'Our map',
      highlight: ['FR', 'JP'],
      stats: [
        { value: 12, label: 'countries' },
        { value: 1500, label: 'photos' },
        { value: 'x', label: 'extra' },
        { value: 4, label: 'never shown' },
      ],
    });
    expect(blob.type).toBe('image/png');
    const ctx = contexts.at(-1);
    expect([ctx.canvas.width, ctx.canvas.height]).toEqual([CARD_WIDTH, CARD_HEIGHT]);
    const texts = textsDrawn(ctx);
    expect(texts.slice(0, 2)).toEqual(['MY TRAVEL MAP', 'Our map']);
    expect(texts).toEqual(expect.arrayContaining(['12', 'COUNTRIES', '1,500', 'PHOTOS', 'x', 'EXTRA', 'France · Japan', 'myplanetview.me']));
    expect(texts).not.toContain('NEVER SHOWN');
  });

  // 19 Dec 2026, the user's redesign: "we dont need this burgandy border", "have a blue water colour
  // background instead", the site's name not in "a colour we dont use"
  it('is drawn in the site’s look: cream paper in a fine gold double edge, a watercolour sea, the site in gold', async () => {
    await drawShareCard({ kicker: 'My travel map', title: 'Our map', highlight: ['FR'], stats: [{ value: 12, label: 'countries' }] });
    const ctx = contexts.at(-1);
    // The paper over the whole card, never the poster's red frame or the site's tan strip
    expect(ctx.calls[0]).toMatchObject({ name: 'fillRect', args: [0, 0, CARD_WIDTH, CARD_HEIGHT], fillStyle: A.paper });
    const fills = ctx.calls.filter((c) => c.name === 'fillRect').map((c) => c.fillStyle);
    expect(fills).not.toContain(C.frame);
    expect(fills).not.toContain(C.strip);
    // The gold double edge, rounded (two stroked paths in gold)
    expect(ctx.calls.filter((c) => c.name === 'stroke' && c.strokeStyle === A.gold).length).toBeGreaterThanOrEqual(2);
    // The sea: the watercolour's first wash, then its washes as soft gradients, and no hard frame round the map
    expect(fills).toContain(A.water.base);
    expect(ctx.createRadialGradient.mock.calls.length).toBeGreaterThan(10);
    expect(ctx.calls.some((c) => c.name === 'strokeRect')).toBe(false);
    // Its corners rounded
    expect(ctx.calls.some((c) => c.name === 'quadraticCurveTo')).toBe(true);
    // The title in navy, the site's address in the darker gold
    expect(ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'Our map').fillStyle).toBe(A.navy);
    expect(ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'myplanetview.me').fillStyle).toBe(A.goldInk);
    // In the site's serif
    expect(ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'Our map').font).toMatch(/Gelasio$/);
  });

  it('draws the same watercolour every time', async () => {
    await drawShareCard({ title: 'Our map', highlight: ['FR'] });
    await drawShareCard({ title: 'Our map', highlight: ['FR'] });
    const washes = (ctx) => ctx.createRadialGradient.mock.calls.map((args) => args.map((n) => Math.round(n)).join(','));
    expect(washes(contexts.at(-1))).toEqual(washes(contexts.at(-2)));
  });

  // A country collection's card (24 Nov 2026): the medal where the map goes, since 19 Dec 2026
  // the site's own (the user: "these medals are terrible"), a picture of it on its ribbon
  it('draws the site’s medal on its ribbon instead of the map, in its metal', async () => {
    vi.stubGlobal('Image', MedalImage);
    await drawShareCard({ kicker: 'Gold medal', title: 'Malta', medal: 'gold', stats: [{ value: 3, label: 'landmarks stamped' }] });
    const ctx = contexts.at(-1);
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(expect.arrayContaining(['GOLD MEDAL', 'Malta', '3', 'LANDMARKS STAMPED', 'myplanetview.me']));
    // The metal's name isn't written on it any more: the kicker says it
    expect(texts).not.toContain('GOLD');
    // No map: no place's shape filled
    expect(fillsOf(ctx, COUNTRY_SHAPES.FR)).toEqual([]);
    const images = ctx.calls.filter((c) => c.name === 'drawImage');
    expect(images).toHaveLength(1);
    const [picture, x, , width, height] = images[0].args;
    expect(picture.src).toBe(medalUrl('gold'));
    // As tall as its room, its own shape, in the middle of the card
    expect(height).toBe(610);
    expect(width / height).toBeCloseTo(medalAspect({ ribbon: true }), 5);
    expect(x + width / 2).toBeCloseTo(CARD_WIDTH / 2, 5);
  });

  it('leaves the medal out, and draws the rest, when its picture can’t be made', async () => {
    vi.stubGlobal('Image', BrokenImage);
    await drawShareCard({ kicker: 'Gold medal', title: 'Malta', medal: 'gold', stats: [{ value: 3, label: 'landmarks stamped' }] });
    const ctx = contexts.at(-1);
    expect(ctx.calls.some((c) => c.name === 'drawImage')).toBe(false);
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['GOLD MEDAL', 'Malta', '3', 'myplanetview.me']));
  });

  // 19 Dec 2026, the user's report: a medal stood high with an empty band under it, and a story's
  // site name sat a third of the way up. The room left over is shared evenly over the medal,
  // between it and its numbers, and under them, on either shape
  it('spaces a medal and its numbers evenly between the title’s rule and the site, on a post and a story', async () => {
    vi.stubGlobal('Image', MedalImage);
    for (const format of ['post', 'story']) {
      const layout = cardLayout(format);
      await drawShareCard({ kicker: 'Silver medal', title: 'Tanzania', medal: 'silver', stats: [{ value: 4, label: 'landmarks stamped' }, { value: 7, label: 'landmarks in Tanzania' }], format });
      const ctx = contexts.at(-1);
      const [, , medalTop, , medalHeight] = ctx.calls.find((c) => c.name === 'drawImage').args;
      expect(medalHeight, format).toBe(format === 'story' ? 740 : 610);
      const label = ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'LANDMARKS STAMPED');
      const number = ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === '4');
      const blockBottom = label.at[1] + 22;
      const above = medalTop - (layout.ruleY + 48);
      const below = layout.contentBottom - blockBottom;
      // The numbers' top (their box starts 100 above the figures' baseline), less the medal's foot
      const between = number.at[1] - 100 - (medalTop + medalHeight) - 50;
      expect(Math.abs(above - below), format).toBeLessThan(2);
      expect(Math.abs(above - between), format).toBeLessThan(2);
      // The site's address at the foot of the room, above a story's bottom band
      const site = ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'myplanetview.me');
      expect(site.at[1], format).toBe(layout.siteLineY);
      expect(site.at[1] + SITE_SIZE / 3, format).toBeLessThanOrEqual(layout.height - layout.clearBottom - (format === 'post' ? 40 : 0));
    }
  });

  // A badge's card (25 Nov 2026): its sticker where the map goes, and what it's for under the numbers
  it('draws a badge’s sticker instead of the map, its icon and number in the deep red, and its note', async () => {
    const icon = iconShape(FaGlobeAsia);
    await drawShareCard({
      kicker: 'New badge',
      title: 'Ten countries',
      badge: { icon, short: '10' },
      note: '10 countries visited or lived in.',
      stats: [{ value: 12, label: 'countries' }],
    });
    const ctx = contexts.at(-1);
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(expect.arrayContaining(['NEW BADGE', 'Ten countries', '10', '12', 'COUNTRIES', '10 countries visited or lived in.', 'myplanetview.me']));
    // No map
    expect(fillsOf(ctx, COUNTRY_SHAPES.FR)).toEqual([]);
    // The parchment disc in its red rings, the tick's disc, tilted
    expect(ctx.calls.filter((c) => c.name === 'arc')).toHaveLength(4);
    expect(ctx.calls.some((c) => c.name === 'rotate')).toBe(true);
    const fills = ctx.calls.filter((c) => c.name === 'fill');
    expect(fills.map((c) => c.fillStyle)).toEqual(expect.arrayContaining([C.sticker.face, C.sticker.tick]));
    expect(ctx.calls.filter((c) => c.name === 'stroke').map((c) => c.strokeStyle)).toEqual(expect.arrayContaining([C.sticker.ring, C.sticker.tickInk]));
    // The icon's own paths, in the deep red
    expect(fillsOf(ctx, icon.paths)).toEqual(icon.paths.map(() => C.sticker.ink));
    // The number, in the deep red too
    expect(ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === '10').fillStyle).toBe(C.sticker.ink);
  });

  it('draws a sticker with no icon or number, and names a card’s places rather than its note', async () => {
    await drawShareCard({ title: 'A badge', badge: { icon: null, short: '' } });
    expect(textsDrawn(contexts.at(-1))).toEqual(['A badge', 'myplanetview.me']);
    await drawShareCard({ title: 'Map', highlight: ['FR'], note: 'Never drawn with places' });
    const texts = textsDrawn(contexts.at(-1));
    expect(texts).toContain('France');
    expect(texts).not.toContain('Never drawn with places');
  });

  // 24 Nov 2026, the user's wish: a one-country trip on that country's own map with its regions
  describe('close up (mapView: fit)', () => {
    // The card's map box: where the watercolour's first wash is laid
    const mapBox = (ctx) => ctx.calls.find((c) => c.name === 'fillRect' && c.fillStyle === A.water.base)?.args;

    it('draws one country on its own map: every region in its pastel, no world', async () => {
      const { default: italy } = await import('@/utils/map/countryMaps/IT.js');
      await drawShareCard({ title: 'Italian summer', highlight: ['IT'], mapView: 'fit' });
      const ctx = contexts.at(-1);
      // No world map: France's shapes aren't drawn
      expect(fillsOf(ctx, COUNTRY_SHAPES.FR)).toEqual([]);
      // Each province, in its own pastel
      for (const area of italy.areas.slice(0, 5)) {
        expect(fillsOf(ctx, area.paths)).toEqual(area.paths.map(() => C.visits[area.colour - 1]));
      }
      // Taller than the world map's box: Italy's shape asks for it, within the limit
      expect(mapBox(ctx)[3]).toBeGreaterThan(400);
      expect(mapBox(ctx)[3]).toBeLessThanOrEqual(600);
      expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['Italy', 'myplanetview.me']));
    });

    it('crops the world round neighbours', async () => {
      await drawShareCard({ title: 'Iberia', highlight: ['ES', 'PT'], mapView: 'fit' });
      const ctx = contexts.at(-1);
      // The world's shapes, Spain in its pastel, scaled up well past the whole world's
      expect(fillsOf(ctx, COUNTRY_SHAPES.ES)[0]).toBe(C.visits[pastelNumberFor('ES') - 1]);
      const scale = mapScale(ctx);
      expect(scale).toBeGreaterThan(((CARD_WIDTH - 140) / MAP_WIDTH) * 4);
    });

    // 17 Dec 2026, the user's report: a small place drawn big from the whole map's outlines is a
    // jagged polygon (Bali in the celebration). A big country keeps its usual outline (the user:
    // "big countries dont need a complex outline").
    it('draws a close-up’s small places from their detailed outlines, a big country from its usual one', async () => {
      const { default: portugal } = await import('@/utils/map/detailShapes/PT.js');
      await drawShareCard({ title: 'Iberia', highlight: ['ES', 'PT'], mapView: 'fit' });
      const close = contexts.at(-1);
      expect(fillsOf(close, portugal)).toEqual(portugal.map(() => C.visits[pastelNumberFor('PT') - 1]));
      expect(fillsOf(close, COUNTRY_SHAPES.PT)).toEqual([]);
      expect(fillsOf(close, COUNTRY_SHAPES.ES)[0]).toBe(C.visits[pastelNumberFor('ES') - 1]);
      // The whole world: the usual outlines, Portugal's too
      await drawShareCard({ title: 'Iberia', highlight: ['ES', 'PT'] });
      const world = contexts.at(-1);
      expect(fillsOf(world, COUNTRY_SHAPES.PT).length).toBeGreaterThan(0);
      expect(fillsOf(world, portugal)).toEqual([]);
    });

    it('keeps the whole world for places far apart, and for a card that doesn’t ask', async () => {
      await drawShareCard({ title: 'Far', highlight: ['US', 'JP'], mapView: 'fit' });
      const far = contexts.at(-1);
      expect(mapScale(far)).toBeCloseTo((CARD_WIDTH - 140) / MAP_WIDTH, 9);
      await drawShareCard({ title: 'Italy', highlight: ['IT'] });
      const world = contexts.at(-1);
      expect(fillsOf(world, COUNTRY_SHAPES.IT).length).toBeGreaterThan(0);
      expect(mapScale(world)).toBeCloseTo((CARD_WIDTH - 140) / MAP_WIDTH, 9);
    });
  });

  it('leaves out the kicker when there’s none', async () => {
    await drawShareCard({ title: '2026 in travel' });
    expect(textsDrawn(contexts.at(-1))[0]).toBe('2026 in travel');
  });

  it('says when the picture couldn’t be made', async () => {
    blobFor = () => null;
    await expect(drawShareCard({ title: 'x' })).rejects.toThrow('The picture couldn’t be made.');
  });
});

// 10 Dec 2026, job 7: a story's shape, 9:16, its words clear of the apps' bars
describe('card formats', () => {
  it('has a post, 4:5, and a story, 9:16 with 250 px kept clear top and bottom; a post for anything else', () => {
    expect(CARD_FORMATS.post).toEqual({ id: 'post', width: 1080, height: 1350, clearTop: 0, clearBottom: 0 });
    expect(CARD_FORMATS.story).toEqual({ id: 'story', width: 1080, height: 1920, clearTop: 250, clearBottom: 250 });
    expect(cardFormat('story').id).toBe('story');
    expect(cardFormat('reel').id).toBe('post');
    expect(cardFormat().id).toBe('post');
  });

  it('lays a post out as the card always was', () => {
    expect(cardLayout('post')).toMatchObject({
      width: CARD_WIDTH,
      height: CARD_HEIGHT,
      kickerY: 124,
      titleY: 214,
      mapTop: 262,
      closeUpMin: 380,
      closeUpMax: 600,
      badgeBoxHeight: 520,
      stripTop: 1200,
      stripHeight: 100,
      siteY: 1264,
      roomBottom: 1175,
    });
    expect(cardLayout()).toEqual(cardLayout('post'));
  });

  it('keeps a story’s kicker, title, map and site strip between its clear bands', () => {
    const story = cardLayout('story');
    expect([story.width, story.height]).toEqual([1080, 1920]);
    expect(story.kickerY - KICKER_SIZE).toBeGreaterThanOrEqual(story.clearTop);
    expect(story.titleY - TITLE_SIZE).toBeGreaterThan(story.kickerY);
    expect(story.mapTop).toBeGreaterThan(story.titleY);
    expect(story.stripTop + story.stripHeight).toBeLessThanOrEqual(story.height - story.clearBottom);
    expect(story.siteY + SITE_SIZE / 3).toBeLessThanOrEqual(story.stripTop + story.stripHeight);
    expect(story.roomBottom).toBeLessThan(story.stripTop);
    // More room for a close-up than a post has
    expect(story.closeUpMax).toBeGreaterThan(cardLayout('post').closeUpMax);
  });

  it('leaves room under the tallest close-up for the numbers and a line of names, on either shape', () => {
    for (const layout of [cardLayout('post'), cardLayout('story')]) {
      // 30 under the map, the numbers' 190, then a line of names' 20 and 40
      expect(layout.roomBottom - (layout.mapTop + layout.closeUpMax + 30), layout.id).toBeGreaterThanOrEqual(190 + 60);
    }
  });

  describe('a story', () => {
    const story = cardLayout('story');
    const stats = [
      { value: 26, label: 'countries' },
      { value: 5, label: 'continents' },
      { value: 1234, label: 'photos' },
    ];
    // Enough places for the names to run to every line the room has
    const many = ['FR', 'JP', 'DE', 'ES', 'IT', 'PT', 'GR', 'TR', 'EG', 'MA', 'KE', 'TZ', 'ZA', 'IN', 'TH', 'VN', 'AU', 'NZ', 'BR', 'AR', 'CL', 'PE', 'MX', 'US', 'CA', 'IS', 'NO'];

    it('is 1080 × 1920, the paper over all of it', async () => {
      const blob = await drawShareCard({ kicker: 'My travel map', title: 'Our map', highlight: ['FR'], stats, format: 'story' });
      expect(blob.type).toBe('image/png');
      const ctx = contexts.at(-1);
      expect([ctx.canvas.width, ctx.canvas.height]).toEqual([1080, 1920]);
      expect(ctx.calls[0]).toMatchObject({ name: 'fillRect', args: [0, 0, 1080, 1920] });
      expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['MY TRAVEL MAP', 'Our map', '26', 'COUNTRIES', 'France', 'myplanetview.me']));
    });

    it('keeps every word of a map card out of the bands, with many places and Antarctica', async () => {
      await drawShareCard({ kicker: 'My travel map', title: 'A very long name for a map of the world', highlight: [...many, 'XS'], stats, format: 'story' });
      expect(wordsInBands(contexts.at(-1), story)).toEqual([]);
    });

    it('keeps a close-up’s words out of the bands, its map taller than a post’s can be', async () => {
      await drawShareCard({ title: 'Italian summer', highlight: ['IT'], stats, mapView: 'fit', format: 'story' });
      const ctx = contexts.at(-1);
      expect(wordsInBands(ctx, story)).toEqual([]);
      const box = ctx.calls.find((c) => c.name === 'fillRect' && c.fillStyle === A.water.base).args;
      expect(box[3]).toBeGreaterThan(600);
      expect(box[3]).toBeLessThanOrEqual(story.closeUpMax);
    });

    it('keeps a medal’s and a badge’s words out of the bands', async () => {
      vi.stubGlobal('Image', MedalImage);
      await drawShareCard({ kicker: 'Gold medal', title: 'Malta', medal: 'gold', stats: [{ value: 3, label: 'landmarks stamped' }], format: 'story' });
      expect(wordsInBands(contexts.at(-1), story)).toEqual([]);
      await drawShareCard({
        kicker: 'New badge',
        title: 'Ten countries',
        badge: { icon: iconShape(FaGlobeAsia), short: '10' },
        note: 'Ten countries visited or lived in, from the first trip abroad to the latest one, counted on your map.',
        stats: [{ value: 12, label: 'countries' }],
        format: 'story',
      });
      const ctx = contexts.at(-1);
      expect(wordsInBands(ctx, story)).toEqual([]);
      expect(textsDrawn(ctx)).toContain('10');
    });

    it('lets the words reach into the bands only on a post, where there are none', async () => {
      await drawShareCard({ title: 'Our map', highlight: many, stats });
      expect(wordsInBands(contexts.at(-1), cardLayout('post'))).toEqual([]);
      // Measured against a story's bands, a post's site line is in the bottom one
      expect(wordsInBands(contexts.at(-1), { ...story, height: CARD_HEIGHT }).length).toBeGreaterThan(0);
    });
  });
});

describe('cardOptions', () => {
  it('picks up to three numbers: countries, continents, then landmarks, photos or trips', () => {
    expect(mapCardStats({ countries: 1, continents: 1, landmarks: 3, photos: 9 })).toEqual([
      { value: 1, label: 'country' },
      { value: 1, label: 'continent' },
      { value: 3, label: 'landmarks' },
    ]);
    expect(mapCardStats({ countries: 2, continents: 2, photos: 1 })[2]).toEqual({ value: 1, label: 'photo' });
    expect(mapCardStats({ countries: 2, continents: 2, trips: 4 })[2]).toEqual({ value: 4, label: 'trips' });
    expect(mapCardStats({})).toEqual([
      { value: 0, label: 'countries' },
      { value: 0, label: 'continents' },
    ]);
    expect(mapCardStats(null)).toEqual([]);
  });

  it('makes a map’s card, in the shown design’s colours', () => {
    const map = {
      name: 'Our map',
      splitUk: true,
      stats: { countries: 1, continents: 1 },
      visits: [
        { countryCode: 'FR', status: 'LIVED' },
        { countryCode: 'JP', status: 'WANT_TO_GO' },
      ],
    };
    expect(mapCardOptions(map, { countries: { FR: '#112233' } })).toEqual({
      kind: 'map',
      kicker: 'My travel map',
      title: 'Our map',
      highlight: ['FR'],
      stats: mapCardStats(map.stats),
      splitUk: true,
      colours: { FR: '#112233' },
      fileName: 'my-planet-view-map.png',
      shareText: 'My travel map: 1 country so far.',
    });
    expect(mapCardOptions({ name: 'x' })).toMatchObject({ highlight: [], colours: null, splitUk: false, shareText: 'My travel map: 0 countries so far.' });
  });
});

// A bucket list item ticked off (10 Dec 2026): its photo as a print where the map goes
describe('a card with a photo', () => {
  const PICTURE = { width: 2000, height: 1000 };

  it('draws the photo in a cream border, cropped to fill its box, and no map', async () => {
    photoAsBlob.mockResolvedValue(new Blob(['jpeg'], { type: 'image/jpeg' }));
    vi.stubGlobal('createImageBitmap', vi.fn().mockResolvedValue(PICTURE));
    await drawShareCard({ kicker: 'Ticked off my bucket list', title: 'Ride a gondola in Venice', highlight: ['IT'], photo: '/display.webp', stats: [{ value: 3, label: 'done' }] });
    expect(photoAsBlob).toHaveBeenCalledWith('/display.webp');
    const ctx = contexts.at(-1);
    const image = ctx.calls.find((c) => c.name === 'drawImage');
    expect(image.args[0]).toBe(PICTURE);
    expect(ctx.calls.some((c) => c.name === 'fillRect' && c.fillStyle === C.print)).toBe(true);
    expect(fillsOf(ctx, COUNTRY_SHAPES.IT)).toEqual([]);
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['TICKED OFF MY BUCKET LIST', 'Ride a gondola in Venice', '3', 'DONE']));
  });

  // A One Shot's Commons photo (19 Dec 2026): its credit under the print, and a public file
  // fetched under its canvas mark, as the postcards fetch theirs
  it('writes a photo’s credit under the print, and asks for a public file under its canvas mark', async () => {
    photoAsBlob.mockResolvedValue(new Blob(['jpeg'], { type: 'image/jpeg' }));
    vi.stubGlobal('createImageBitmap', vi.fn().mockResolvedValue(PICTURE));
    const url = 'https://media.example/oneShotPhotos/route-66-1200.webp';
    await drawShareCard({ kicker: 'Life’s One Shots', title: 'Route 66', highlight: ['US'], photo: url, photoCredit: 'Photo: Dietmar Rabich, CC BY-SA 4.0' });
    expect(photoAsBlob).toHaveBeenCalledWith(`${url}?canvas=1`);
    expect(textsDrawn(contexts.at(-1))).toContain('Photo: Dietmar Rabich, CC BY-SA 4.0');
  });

  it('writes no credit when the photo can’t be fetched, the map in its place', async () => {
    photoAsBlob.mockRejectedValue(new Error('offline'));
    await drawShareCard({ title: 'Route 66', highlight: ['US'], photo: '/route-66.webp', photoCredit: 'Photo: Dietmar Rabich, CC BY-SA 4.0' });
    expect(textsDrawn(contexts.at(-1))).not.toContain('Photo: Dietmar Rabich, CC BY-SA 4.0');
  });

  it('draws the map instead when the photo can’t be fetched', async () => {
    photoAsBlob.mockRejectedValue(new Error('offline'));
    await drawShareCard({ title: 'Ride a gondola in Venice', highlight: ['IT'], photo: '/display.webp' });
    const ctx = contexts.at(-1);
    expect(ctx.calls.some((c) => c.name === 'drawImage')).toBe(false);
    expect(fillsOf(ctx, COUNTRY_SHAPES.IT).length).toBeGreaterThan(0);
  });

  // 22 Dec 2026: a One Shot's print, its credit, its two numbers and its place were more than a
  // post's room, and the place's name was written over the site's address
  it('makes the print shorter when it, its credit, the numbers and the place don’t all fit, so the place clears the site', async () => {
    photoAsBlob.mockResolvedValue(new Blob(['jpeg'], { type: 'image/jpeg' }));
    vi.stubGlobal('createImageBitmap', vi.fn().mockResolvedValue(PICTURE));
    const credit = 'Photo: Giles Laurent, CC BY-SA 4.0';
    for (const format of ['post', 'story']) {
      const layout = cardLayout(format);
      await drawShareCard({
        kicker: 'Life’s One Shots',
        title: 'African elephant',
        highlight: ['TZ'],
        stats: [
          { value: 11, label: 'animals seen' },
          { value: 80, label: 'on the list' },
        ],
        photo: '/elephant.webp',
        photoCredit: credit,
        format,
      });
      const ctx = contexts.at(-1);
      const texts = ctx.calls.filter((c) => c.name === 'fillText');
      const place = texts.find((c) => c.args[0] === 'Tanzania');
      const site = texts.find((c) => c.args[0] === 'myplanetview.me');
      expect(place.args[2]).toBeLessThanOrEqual(layout.contentBottom);
      expect(site.args[2] - place.args[2]).toBeGreaterThanOrEqual(64);
      // The credit still under the print, the numbers under the credit
      const frame = ctx.calls.find((c) => c.name === 'fillRect' && c.fillStyle === C.print);
      const creditLine = texts.find((c) => c.args[0] === credit);
      const figure = texts.find((c) => c.args[0] === '11');
      expect(creditLine.args[2]).toBeGreaterThan(frame.args[1] + frame.args[3]);
      expect(figure.args[2]).toBeGreaterThan(creditLine.args[2]);
      if (format === 'post') expect(frame.args[3]).toBeLessThan(layout.closeUpMax + 36);
    }
  });

  it('leaves a print at its full height when everything fits', async () => {
    photoAsBlob.mockResolvedValue(new Blob(['jpeg'], { type: 'image/jpeg' }));
    vi.stubGlobal('createImageBitmap', vi.fn().mockResolvedValue(PICTURE));
    await drawShareCard({ title: 'Ride a gondola in Venice', highlight: ['IT'], photo: '/display.webp', format: 'story' });
    const frame = contexts.at(-1).calls.find((c) => c.name === 'fillRect' && c.fillStyle === C.print);
    expect(frame.args[3]).toBe(cardLayout('story').closeUpMax + 36);
  });

  it('draws a print of the height it’s given', () => {
    const ctx = fakeContext();
    const layout = cardLayout('post');
    expect(drawCardPhoto(ctx, { layout, top: 300, picture: PICTURE, height: 500 })).toBe(518);
    const frame = ctx.calls.find((c) => c.name === 'fillRect' && c.fillStyle === C.print);
    expect(frame.args[3]).toBe(500 + 36);
  });

  it('crops a picture to cover its box, as CSS’s cover does, and says how tall it is', () => {
    const ctx = fakeContext();
    const layout = cardLayout('post');
    const height = drawCardPhoto(ctx, { layout, top: 300, picture: PICTURE });
    expect(height).toBe(layout.closeUpMax + 18);
    const [, x, y, w, h] = ctx.calls.find((c) => c.name === 'drawImage').args;
    const box = { width: layout.width - 180, height: layout.closeUpMax };
    const scale = Math.max(box.width / 2000, box.height / 1000);
    expect([w, h]).toEqual([2000 * scale, 1000 * scale]);
    expect(x).toBeCloseTo(90 + (box.width - w) / 2);
    expect(y).toBeCloseTo(300 + (box.height - h) / 2);
  });
});
