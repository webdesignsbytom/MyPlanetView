// A postcard's postage stamp on its canvas (utils/postcards/postcardStamp.js; 25 Dec 2026, the
// user: "replace any stamps on the site with these"): the decorative stamp picked for the card's
// place, in its scene's shape, against a stand-in canvas
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { drawPostageStamp, mixOklab, postcardStamp, postcardStampUrl, sceneSvg, sceneTones, stampHeight } from '@/utils/postcards/postcardStamp';
import { sceneMarkup } from '@/components/scrapbook/art/sceneMarkup';
import { STAMP_COLOURS } from '@/utils/constants/brandColours';
import { STAMP_TINTS, stampTintFor } from '@/utils/scrapbook/stampModel';
import { stampOutline } from '@/utils/scrapbook/stampOutlines';
import { SCENE_NAMES, STAMP_SHAPES, sceneCaption, sceneForPlace, sceneLook } from '@/utils/scrapbook/stampScenes';
import { fakeContext, textsDrawn } from '../shareCard/fakeCanvas';

const scene = { naturalWidth: 520, naturalHeight: 600, name: 'scene' };
const BOX = { x: 800, y: 60, w: 168, h: 208 };
const stampOf = (name, code = 'FR') => ({ ...postcardStamp(code), scene: name, look: sceneLook(name), words: sceneCaption(name) });

// Each sheet made while drawing
let sheets = [];
beforeEach(() => {
  sheets = [];
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const sheet = fakeContext(this);
    sheets.push(sheet);
    return sheet;
  });
});
afterEach(() => vi.restoreAllMocks());

describe('the colours', () => {
  it('mixes as CSS’s color-mix in oklab does', () => {
    expect(mixOklab('#000000', '#ffffff', 50)).toBe('#636363');
    expect(mixOklab('#a94a63', '#1f1c1a', 0)).toBe('#a94a63');
    expect(mixOklab('#a94a63', '#1f1c1a', 100)).toBe('#1f1c1a');
  });

  it('gives a field the stylesheet’s tones: darker to the ink, paler to the paper', () => {
    const tones = sceneTones(STAMP_COLOURS.fields['leaf-deep']);
    expect(tones[3]).toBe(STAMP_COLOURS.fields['leaf-deep']);
    expect(tones[0]).toBe(mixOklab(tones[3], STAMP_COLOURS.corner, 70));
    expect(tones.hi).toBe(mixOklab(tones[3], STAMP_COLOURS.note, 86));
    expect(tones.gold).toBe(STAMP_COLOURS.gold);
    const lightness = (hex) => [1, 3, 5].reduce((sum, i) => sum + parseInt(hex.slice(i, i + 2), 16), 0);
    const order = [0, 1, 2, 3, 4, 5, 'hi'].map((key) => lightness(tones[key]));
    expect(order).toEqual([...order].sort((a, b) => a - b));
  });

  it('has a colour for every shade a stamp takes', () => {
    for (const tint of STAMP_TINTS) expect(STAMP_COLOURS.fields[tint], tint).toMatch(/^#[0-9a-f]{6}$/);
  });
});

describe('the stamp a card gets', () => {
  it('is the scene picked for its place, on the place’s shade, with the scene’s look and words', () => {
    for (const code of ['FR', 'JP', 'PE', 'XB']) {
      const stamp = postcardStamp(code);
      expect(stamp.scene, code).toBe(sceneForPlace(code));
      expect(stamp.tint, code).toBe(stampTintFor(code));
      expect(stamp.field, code).toBe(STAMP_COLOURS.fields[stamp.tint]);
      expect(stamp.look, code).toEqual(sceneLook(stamp.scene));
      expect(stamp.words, code).toBe(sceneCaption(stamp.scene));
    }
  });

  it('draws its scene as a picture of its own, in its field’s tones', () => {
    const stamp = postcardStamp('FR');
    const markup = sceneMarkup(stamp.scene);
    expect(markup.viewBox).toBe('0 0 52 60');
    expect(markup.inner).toMatch(/class="s-/);
    const svg = sceneSvg(markup, stamp.field);
    expect(svg).toMatch(/^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="0 0 52 60" width="520" height="600"><style>/);
    const tones = sceneTones(stamp.field);
    for (const rule of [`.s-0{fill:${tones[0]}}`, `.s-hi{fill:${tones.hi}}`, `.s-line-0{stroke:${tones[0]}}`, `.s-stop-2{stop-color:${tones[2]}}`, `.s-gold{fill:${STAMP_COLOURS.gold}}`]) {
      expect(svg).toContain(rule);
    }
    expect(svg).toContain(markup.inner);
    const url = postcardStampUrl(stamp);
    expect(url.startsWith('data:image/svg+xml;charset=utf-8,')).toBe(true);
    // The same picture, but for its gradients' ids (each drawing's own)
    const sameIds = (text) => text.replace(/_r_[0-9a-z]+_/g, '_r_');
    expect(sameIds(decodeURIComponent(url.slice(url.indexOf(',') + 1)))).toBe(sameIds(svg));
    expect(postcardStampUrl(null)).toBeNull();
  });

  it('draws every scene', () => {
    for (const name of SCENE_NAMES) expect(sceneMarkup(name)?.inner.length, name).toBeGreaterThan(100);
  });
});

describe('drawPostageStamp', () => {
  it('is each shape’s height, 100 wide', () => {
    expect(stampHeight('upright')).toBe(125);
    expect(stampHeight('wide')).toBe(80);
    expect(stampHeight('square')).toBe(100);
    expect(stampHeight('tall')).toBeCloseTo(166.67, 1);
    expect(stampHeight('round')).toBe(stampOutline('round').height);
    expect(stampHeight('block')).toBeGreaterThan(125);
  });

  it('draws every scene’s stamp as big as fits, at the box’s top right, its scene, value and words inside it', () => {
    for (const name of SCENE_NAMES) {
      sheets = [];
      const stamp = stampOf(name);
      const ctx = fakeContext();
      const placed = drawPostageStamp(ctx, BOX, stamp, scene, { shade: '#000000' });
      const [sheet] = sheets;
      // Fitted: as wide or as tall as the box, never past it, at its top right
      expect(placed.w <= BOX.w && placed.h <= BOX.h, name).toBe(true);
      expect(placed.w === BOX.w || placed.h === BOX.h, name).toBe(true);
      expect(placed.x + placed.w, name).toBe(BOX.x + BOX.w);
      expect(placed.y, name).toBe(BOX.y);
      expect(placed.w / placed.h, name).toBeCloseTo(100 / stampHeight(stamp.look.shape), 1);
      // The sheet, with its shadow, on the card
      const put = ctx.calls.find((c) => c.name === 'drawImage');
      expect(put.args, name).toEqual([sheet.canvas, placed.x, placed.y]);
      // The scene (a quarter on each of a block's four), its value, its words, never the place's
      expect(sheet.calls.filter((c) => c.name === 'drawImage' && c.args[0] === scene).length, name).toBe(stamp.look.shape === 'block' ? 4 : 1);
      const texts = textsDrawn(sheet);
      expect(texts.filter((text) => text === stamp.look.value).length, name).toBe(stamp.look.shape === 'block' ? 4 : 1);
      const words = stamp.words.toUpperCase();
      expect(texts.some((text) => words.startsWith(text) || text === words), name).toBe(true);
      expect(texts.join(' '), name).not.toContain('FRANCE');
      if (stamp.look.overprint) expect(texts, name).toContain(stamp.look.overprint.toUpperCase());
      // Every word inside the stamp
      for (const call of sheet.calls.filter((c) => c.name === 'fillText')) {
        expect(call.at[0] >= 0 && call.at[0] <= placed.w && call.at[1] >= 0 && call.at[1] <= placed.h, `${name}: ${call.args[0]}`).toBe(true);
      }
    }
  });

  it('cuts its perforations out of its paper, along every edge of a cut shape', () => {
    const stamp = stampOf('hummingbird');
    drawPostageStamp(fakeContext(), BOX, stamp, scene, { shade: '#000000' });
    const holes = sheets[0].calls.filter((c) => c.name === 'arc');
    expect(holes).toHaveLength(stampOutline('diamond').holes.length);
    expect(holes.map((c) => c.args.slice(0, 2))).toEqual(stampOutline('diamond').holes);
  });

  it('prints a gold stamp’s value and frame in gold, a usual one’s in the paper’s white', () => {
    const gold = Object.entries(Object.fromEntries(SCENE_NAMES.map((name) => [name, sceneLook(name)]))).find(([, look]) => look.gold)[0];
    drawPostageStamp(fakeContext(), BOX, stampOf(gold), scene, { shade: '#000000' });
    drawPostageStamp(fakeContext(), BOX, stampOf('mountains'), scene, { shade: '#000000' });
    const valueInk = (sheet, value) => sheet.calls.find((c) => c.name === 'fillText' && c.args[0] === value).fillStyle;
    expect(valueInk(sheets[0], sceneLook(gold).value)).toBe(STAMP_COLOURS.gold);
    expect(valueInk(sheets[1], sceneLook('mountains').value)).toBe(STAMP_COLOURS.note);
  });

  it('comes in every shape on the cards', () => {
    const shapes = new Set(SCENE_NAMES.map((name) => sceneLook(name).shape));
    expect(shapes).toEqual(new Set(STAMP_SHAPES));
  });

  it('is drawn without its sheet where no canvas can be had', () => {
    vi.restoreAllMocks();
    const ctx = fakeContext();
    expect(drawPostageStamp(ctx, BOX, stampOf('castle'), scene, { shade: '#000000' })).toMatchObject({ y: BOX.y });
    expect(ctx.calls).toEqual([]);
  });
});
