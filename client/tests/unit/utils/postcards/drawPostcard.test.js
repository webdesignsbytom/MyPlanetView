// A postcard drawn on two canvases (utils/postcards/drawPostcard.js), against a stand-in canvas
import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  FRONT_FACES,
  HAND,
  MESSAGE_FACES,
  POSTCARD_HEIGHT,
  POSTCARD_WIDTH,
  arcText,
  canvasPng,
  drawBack,
  drawCover,
  drawFront,
  drawPostcard,
  blockLetterLines,
  frontFaceOf,
  frontWordsOf,
  messageFaceOf,
  insetFor,
  loadImage,
  loadPostcardImages,
  messageLayout,
  paletteFor,
} from '@/utils/postcards/drawPostcard';
import { POSTCARD_COLOURS } from '@/utils/constants/brandColours';
import { POSTCARD_FRONT_FONTS, POSTCARD_MESSAGE_FONTS } from '@/utils/postcards/postcardRules';
import { postcardStamp } from '@/utils/postcards/postcardStamp';
import { FakePath2D, fakeContext, textsDrawn } from '../shareCard/fakeCanvas';

const img = (w, h, name = 'img') => ({ naturalWidth: w, naturalHeight: h, name });
const OUTLINE = { paths: ['M0 0 L10 0 L10 10 Z'], viewBox: '0 0 10 10' };
const ART = {
  kind: 'COUNTRY',
  placeName: 'France',
  subtitle: 'Paris, Banks of the Seine',
  cover: { url: '/c.webp', isPoster: false },
  poster: { url: '/p.webp', ratio: 2 / 3 },
  outline: OUTLINE,
  colour: '#ff6d6a',
  postage: postcardStamp('FR'),
  credit: 'Photo: A. B., CC BY-SA 4.0',
};
const IMAGES = { cover: img(1200, 800, 'cover'), postage: img(520, 600, 'scene') };
const CARD = { kind: 'COUNTRY', countryCode: 'FR', style: 'classic', message: 'Bonjour Gran!\nParis is lovely.', toName: 'Gran', fromName: 'Charlie', sentAt: '2026-11-26T10:00:00.000Z' };
const drawnImages = (ctx) => ctx.calls.filter((c) => c.name === 'drawImage').map((c) => c.args[0]?.name);

beforeEach(() => {
  vi.stubGlobal('Path2D', FakePath2D);
});

describe('the styles', () => {
  it('has each style’s colours and edge, and the classic for one it doesn’t know', () => {
    expect(paletteFor('night')).toBe(POSTCARD_COLOURS.night);
    expect(paletteFor('neon')).toBe(POSTCARD_COLOURS.classic);
    expect(insetFor('airmail')).toBeGreaterThan(insetFor('classic'));
    expect(insetFor('neon')).toBe(insetFor('classic'));
  });
});

describe('the fonts', () => {
  it('has a face for every font the rules offer, and the first of them for one it doesn’t know', () => {
    expect(Object.keys(FRONT_FACES)).toEqual([...POSTCARD_FRONT_FONTS]);
    expect(Object.keys(MESSAGE_FACES)).toEqual([...POSTCARD_MESSAGE_FONTS]);
    expect(frontFaceOf({ frontFont: 'serif' })).toBe(FRONT_FACES.serif);
    expect(frontFaceOf({ frontFont: 'gothic' })).toBe(FRONT_FACES.block);
    expect(frontFaceOf(null)).toBe(FRONT_FACES.block);
    expect(messageFaceOf({ messageFont: 'typed' })).toBe(MESSAGE_FACES.typed);
    expect(messageFaceOf({})).toBe(MESSAGE_FACES.script);
    expect(MESSAGE_FACES.script.family).toBe(HAND);
  });

  it('writes the message and the names in the chosen hand, and a card with none in the script', () => {
    for (const [value, face] of Object.entries(MESSAGE_FACES)) {
      const ctx = fakeContext();
      drawBack(ctx, { ...CARD, messageFont: value }, ART, IMAGES);
      for (const text of ['Bonjour Gran!', 'Charlie', 'Gran']) {
        expect(ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === text).font, `${value} ${text}`).toContain(face.family);
      }
    }
    const plain = fakeContext();
    drawBack(plain, CARD, ART, IMAGES);
    expect(plain.calls.find((c) => c.name === 'fillText' && c.args[0] === 'Bonjour Gran!').font).toContain(HAND);
  });

  it('has the place’s own words on the front unless the card has its own, three rows', () => {
    expect(frontWordsOf(CARD, ART)).toEqual({ ribbon: 'Greetings from', name: 'France', subtitle: 'Paris, Banks of the Seine' });
    expect(frontWordsOf({ ...CARD, frontLines: [] }, ART).ribbon).toBe('Greetings from');
    expect(frontWordsOf({ ...CARD, frontLines: ['Hello from', 'Paris', 'Mon amour'] }, ART)).toEqual({ ribbon: 'Hello from', name: 'Paris', subtitle: 'Mon amour' });
    // A blank row is left out, and a blank name is the place's
    expect(frontWordsOf({ ...CARD, frontLines: ['', ' ', 'Hi'] }, ART)).toEqual({ ribbon: '', name: 'France', subtitle: 'Hi' });
  });

  it('keeps a wide typeface’s message inside its box by starting smaller', () => {
    const ctx = fakeContext();
    const layout = messageLayout(ctx, 'Hi', { w: 500, h: 400, ...MESSAGE_FACES.typed });
    expect(layout.size).toBe(MESSAGE_FACES.typed.max);
  });
});

describe('the words', () => {
  it('lays a message out with its own line breaks, as big as fits', () => {
    const ctx = fakeContext();
    const short = messageLayout(ctx, 'Hi Gran!\n\nSunny here.', { w: 500, h: 400 });
    expect(short.size).toBe(40);
    expect(short.lines).toEqual(['Hi Gran!', '', 'Sunny here.']);
    expect(ctx.font).toContain(HAND);
  });

  it('shrinks a long one to fit, and cuts it short at the smallest size', () => {
    const ctx = fakeContext();
    const long = messageLayout(ctx, 'word '.repeat(120), { w: 400, h: 300 });
    expect(long.size).toBeLessThan(40);
    expect(long.lines.length * long.lineHeight).toBeLessThanOrEqual(300 + long.lineHeight);
    const huge = messageLayout(ctx, 'word '.repeat(2000), { w: 200, h: 100, min: 22 });
    expect(huge.size).toBe(22);
    expect(huge.lines.at(-1).endsWith('…')).toBe(true);
  });

  it('sets a place’s name in big capitals, on one line when it fits, else two or three', () => {
    const ctx = fakeContext();
    const france = blockLetterLines(ctx, 'France', { width: 1000 });
    expect(france.lines).toEqual(['FRANCE']);
    expect(france.size).toBeGreaterThan(200);
    const bosnia = blockLetterLines(ctx, 'Bosnia and Herzegovina', { width: 1000 });
    expect(bosnia.lines.length).toBeGreaterThan(1);
    expect(bosnia.lines.join(' ')).toBe('BOSNIA AND HERZEGOVINA');
    expect(ctx.font).toContain('700');
  });

  it('writes round a circle, a letter at a time', () => {
    const ctx = fakeContext();
    arcText(ctx, 'PERU', { cx: 100, cy: 100, r: 50 });
    expect(textsDrawn(ctx)).toEqual(['P', 'E', 'R', 'U']);
    expect(ctx.rotate).toHaveBeenCalledTimes(4);
  });
});

describe('the pictures', () => {
  it('crops a picture to fill its box, round its middle', () => {
    const ctx = fakeContext();
    drawCover(ctx, img(400, 200), { x: 0, y: 0, w: 100, h: 100 });
    expect(ctx.drawImage.mock.calls[0].slice(1)).toEqual([100, 0, 200, 200, 0, 0, 100, 100]);
  });

  it('loads the cover and the stamp’s scene, drawn as a picture of its own', async () => {
    const load = vi.fn(async (src) => (src ? img(10, 10, src) : null));
    const images = await loadPostcardImages({ ...ART, cover: { url: '/p.webp', isPoster: true } }, load);
    expect(images.cover.name).toBe('/p.webp');
    expect(images.postage.name).toMatch(/^data:image\/svg\+xml;charset=utf-8,/);
    expect(decodeURIComponent(images.postage.name)).toContain('<style>');
    expect(load).toHaveBeenCalledTimes(2);
    expect(await loadPostcardImages({ ...ART, cover: null, postage: null }, load)).toEqual({ cover: null, postage: null });
  });

  it('gives no picture for no address', async () => {
    await expect(loadImage(null)).resolves.toBeNull();
  });

  it('asks another site for a picture with CORS (so the canvas can be saved), never this site’s own or a blob', async () => {
    const made = [];
    class FakeImage {
      constructor() {
        made.push(this);
      }

      set src(value) {
        this.source = value;
        if (value.includes('broken')) this.onerror();
        else this.onload();
      }
    }
    vi.stubGlobal('Image', FakeImage);
    try {
      const other = await loadImage('https://media.example.com/poster.webp?canvas=1');
      expect(other.crossOrigin).toBe('anonymous');
      expect(other.source).toBe('https://media.example.com/poster.webp?canvas=1');
      expect((await loadImage('/local-media/poster.webp')).crossOrigin).toBeUndefined();
      expect((await loadImage(`${window.location.origin}/assets/model.webp`)).crossOrigin).toBeUndefined();
      expect((await loadImage('blob:http://x/1')).crossOrigin).toBeUndefined();
      // One that can't be had: drawn without it
      await expect(loadImage('https://media.example.com/broken.webp')).resolves.toBeNull();
      expect(made).toHaveLength(5);
    } finally {
      vi.unstubAllGlobals();
      vi.stubGlobal('Path2D', FakePath2D);
    }
  });
});

describe('the front', () => {
  let contexts;
  beforeEach(() => {
    // The faces of the big letters are drawn on a canvas of their own
    contexts = [];
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
      const ctx = fakeContext(this);
      contexts.push(ctx);
      return ctx;
    });
  });
  const stroked = (ctx) => ctx.calls.filter((c) => c.name === 'strokeText').map((c) => c.args[0]);

  it('draws the big letters in the chosen front font', () => {
    for (const [value, face] of Object.entries(FRONT_FACES)) {
      const ctx = fakeContext();
      drawFront(ctx, { ...CARD, frontFont: value }, ART, IMAGES);
      const letters = ctx.calls.find((c) => c.name === 'strokeText' && c.args[0] === 'FRANCE');
      expect(letters.font, value).toContain(face.family);
    }
  });

  it('draws a card’s own three rows on the front', () => {
    const ctx = fakeContext();
    drawFront(ctx, { ...CARD, frontLines: ['Hello from', 'Paris', 'Mon amour'] }, ART, IMAGES);
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(expect.arrayContaining(['Hello from', 'PARIS', 'Mon amour']));
    expect(texts).not.toContain('Greetings from');
    const bare = fakeContext();
    drawFront(bare, { ...CARD, frontLines: ['', 'Paris', ''] }, ART, IMAGES);
    expect(textsDrawn(bare)).not.toContain('Greetings from');
    expect(textsDrawn(bare)).not.toContain('Paris, Banks of the Seine');
  });

  it('keeps a long ribbon, tails and all, on the photo', () => {
    const ctx = fakeContext();
    drawFront(ctx, { ...CARD, frontLines: ['Wishing you were here with us', 'Paris', ''] }, ART, IMAGES);
    // The ribbon is drawn after translating to its corner: that corner and its width
    const at = ctx.calls.findIndex((c) => c.name === 'fillRect' && c.args[0] === 0 && c.args[1] === 0 && c.args[3] < 100 && c.args[3] > 20);
    expect(at).toBeGreaterThan(0);
    const x = ctx.calls.slice(0, at).findLast((c) => c.name === 'translate').args[0];
    const width = ctx.calls[at].args[2];
    expect(x).toBeGreaterThan(18);
    expect(x + width).toBeLessThan(1200 - 18);
  });

  it('covers the card with its photo, then “Greetings from” on a ribbon over the place’s name in big letters', () => {
    const ctx = fakeContext();
    drawFront(ctx, CARD, ART, IMAGES);
    // The photo across the card inside its edge
    const cover = ctx.calls.find((c) => c.name === 'drawImage');
    expect(cover.args[0].name).toBe('cover');
    expect(cover.args.slice(5)).toEqual([18, 18, 1164, 764]);
    expect(textsDrawn(ctx)).toContain('Greetings from');
    // The letters' 3D side and outline on the card, their faces the photo cut to them
    expect(textsDrawn(ctx).filter((t) => t === 'FRANCE').length).toBeGreaterThan(5);
    expect(stroked(ctx)).toContain('FRANCE');
    const [faces, mask] = contexts;
    expect(faces.calls.find((c) => c.name === 'drawImage').args[0].name).toBe('cover');
    // Cut to a mask of the letters, drawn on its own
    expect(textsDrawn(mask)).toEqual(['FRANCE']);
    expect(faces.calls.some((c) => c.name === 'drawImage' && c.args[0] === mask.canvas)).toBe(true);
    expect(ctx.calls.some((c) => c.name === 'drawImage' && c.args[0] === faces.canvas)).toBe(true);
    // What the photo is of, under the letters
    expect(stroked(ctx)).toContain('Paris, Banks of the Seine');
  });

  it('shades the photo towards its edges, and gives vintage and night their wash', () => {
    const ctx = fakeContext();
    drawFront(ctx, CARD, ART, IMAGES);
    expect(ctx.createRadialGradient).toHaveBeenCalled();
    const vintage = fakeContext();
    drawFront(vintage, { ...CARD, style: 'vintage' }, ART, IMAGES);
    expect(vintage.calls.some((c) => c.name === 'fillRect' && c.fillStyle === POSTCARD_COLOURS.vintage.tint)).toBe(true);
    const night = fakeContext();
    drawFront(night, { ...CARD, style: 'night' }, ART, IMAGES);
    expect(night.calls.some((c) => c.name === 'fillRect' && c.fillStyle === POSTCARD_COLOURS.night.tint)).toBe(true);
    const classic = fakeContext();
    drawFront(classic, CARD, ART, IMAGES);
    expect(classic.calls.some((c) => c.name === 'fillRect' && c.fillStyle === POSTCARD_COLOURS.vintage.tint)).toBe(false);
  });

  it('draws the outline on the sea when the place has no photo or poster, the letters’ faces plain', () => {
    const ctx = fakeContext();
    drawFront(ctx, CARD, { ...ART, cover: null, subtitle: null }, { ...IMAGES, cover: null });
    expect(ctx.calls.some((c) => c.name === 'fill' && c.args[0]?.d === OUTLINE.paths[0])).toBe(true);
    // The faces plain: no photo drawn on them, only the mask that cuts them
    const [faces, mask] = contexts;
    expect(faces.calls.filter((c) => c.name === 'drawImage').map((c) => c.args[0])).toEqual([mask.canvas]);
    expect(stroked(ctx)).not.toContain('Paris, Banks of the Seine');
  });

  it('sets a long name on more lines, the photo through every line', () => {
    const ctx = fakeContext();
    drawFront(ctx, { ...CARD, countryCode: 'BA' }, { ...ART, placeName: 'Bosnia and Herzegovina' }, IMAGES);
    const lines = [...new Set(stroked(ctx).filter((t) => /^[A-Z ]+$/.test(t)))];
    expect(lines.length).toBeGreaterThan(1);
    expect(lines.join(' ')).toBe('BOSNIA AND HERZEGOVINA');
    // Every line on the one mask, which cuts the faces once
    const [faces, mask] = contexts;
    expect(textsDrawn(mask)).toEqual(lines);
    expect(faces.calls.filter((c) => c.name === 'drawImage' && c.args[0] === mask.canvas)).toHaveLength(1);
  });

  it('edges an airmail card in stripes', () => {
    const ctx = fakeContext();
    drawFront(ctx, { ...CARD, style: 'airmail' }, ART, IMAGES);
    const stripes = POSTCARD_COLOURS.airmail.stripes;
    const fills = ctx.calls.filter((c) => c.name === 'fill').map((c) => c.fillStyle);
    expect(fills).toEqual(expect.arrayContaining([...stripes]));
  });
});

describe('the back', () => {
  it('writes the message, who it’s from and to, the stamp, the postmark and the site', () => {
    const sheets = [];
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
      const sheet = fakeContext(this);
      sheets.push(sheet);
      return sheet;
    });
    const ctx = fakeContext();
    drawBack(ctx, CARD, ART, IMAGES);
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(expect.arrayContaining(['POST CARD', 'Bonjour Gran!', 'Paris is lovely.', 'Charlie', 'To:', 'Gran', '26 NOV', '2026', 'Photo: A. B., CC BY-SA 4.0  ·  myplanetview.me']));
    // The decorative stamp picked for the place (25 Dec 2026, the user: "replace any stamps on
    // the site with these"): its scene on its sheet, the sheet on the card
    expect(sheets).toHaveLength(1);
    expect(drawnImages(sheets[0])).toEqual(['scene']);
    expect(ctx.calls.some((c) => c.name === 'drawImage' && c.args[0] === sheets[0].canvas)).toBe(true);
    expect(textsDrawn(sheets[0])).toContain(ART.postage.look.value);
    // The place round the postmark a letter at a time
    expect(texts).toEqual(expect.arrayContaining(['F', 'R', 'A', 'N', 'C', 'E']));
    vi.restoreAllMocks();
  });

  it('credits a landmark’s photo, and says “by air mail” on an airmail card', () => {
    const ctx = fakeContext();
    drawBack(ctx, { ...CARD, style: 'airmail', toName: null, fromName: null }, { ...ART, credit: 'Photo: A. B., CC BY-SA 4.0' }, IMAGES);
    const texts = textsDrawn(ctx);
    expect(texts).toContain('BY AIR MAIL');
    expect(texts).toContain('Photo: A. B., CC BY-SA 4.0  ·  myplanetview.me');
    expect(texts).not.toContain('Gran');
  });

  it('prints the stamp’s field and words when its scene’s picture couldn’t be had', () => {
    const sheets = [];
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
      const sheet = fakeContext(this);
      sheets.push(sheet);
      return sheet;
    });
    drawBack(fakeContext(), CARD, ART, { ...IMAGES, postage: null });
    expect(drawnImages(sheets[0])).toEqual([]);
    expect(sheets[0].calls.some((c) => c.fillStyle === ART.postage.field)).toBe(true);
    expect(textsDrawn(sheets[0])).toContain(ART.postage.look.value);
    vi.restoreAllMocks();
  });
});

describe('drawPostcard', () => {
  it('draws both sides at 1200 × 800 from the pictures given, and makes PNGs of them', async () => {
    const contexts = [];
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
      const ctx = fakeContext(this);
      contexts.push(ctx);
      return ctx;
    });
    vi.spyOn(HTMLCanvasElement.prototype, 'toBlob').mockImplementation((callback, type) => callback(new Blob(['png'], { type })));
    const { front, back } = await drawPostcard(CARD, ART, IMAGES);
    expect([front.width, front.height, back.width, back.height]).toEqual([POSTCARD_WIDTH, POSTCARD_HEIGHT, POSTCARD_WIDTH, POSTCARD_HEIGHT]);
    // The front, the back, the big letters' faces and their mask, and the stamp's sheet
    expect(contexts).toHaveLength(5);
    expect(contexts.filter((ctx) => textsDrawn(ctx).includes('POST CARD'))).toHaveLength(1);
    const blob = await canvasPng(front);
    expect(blob.type).toBe('image/png');
    vi.restoreAllMocks();
  });
});
